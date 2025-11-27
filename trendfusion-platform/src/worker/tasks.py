import uuid
import asyncio
from asgiref.sync import async_to_sync
from celery import shared_task, group
from celery.utils.log import get_task_logger

# Import Services
from src.services.visual.generator import image_gen_service
from src.services.compositor.engine import compositor_engine
from src.services.storage.manager import storage_service
# Assuming prompt_refiner is implemented in src/services/visual/prompt_refiner.py
from src.services.visual.prompt_refiner import prompt_refiner
from src.services.trends.aggregator import trend_aggregator
from src.db.session import AsyncSessionLocal
from src.db.models.trend import TrendHistory

logger = get_task_logger(__name__)
redis_client = redis.from_url(settings.REDIS_URL)

@shared_task(name="src.worker.tasks.generate_single_variant")
def generate_single_variant(concept_id: str, prompt: str, product_name: str, tagline: str, variant_index: int):
    """
    Worker Task: Handles the generation of a SINGLE visual asset.
    Includes: DALL-E Gen -> Compositing -> WebP Optimization -> S3 Upload.
    """
    logger.info(f"🎨 [Variant {variant_index}] Starting generation for {concept_id}")
    
    try:
        # 1. Generate Raw Texture (DALL-E 3)
        # Note: This takes ~10-15 seconds
        raw_texture_bytes = image_gen_service.generate_moodboard(prompt)
        
        # 2. Composite Branding (Pillow)
        # Adds logo, product name, and safe zones
        final_label_bytes = compositor_engine.create_label_texture(
            background_bytes=raw_texture_bytes,
            product_name=product_name,
            tagline=tagline
        )

        # 3. Optimize & Upload (WebP to S3)
        # We use a unique filename structure
        file_key = f"projects/{concept_id}/variant_{variant_index}_{uuid.uuid4().hex[:6]}.png"
        
        # The storage manager handles the WebP conversion internally now (as per optimizations)
        public_url = storage_service.optimize_and_upload(final_label_bytes, file_key)
        
        logger.info(f"✅ [Variant {variant_index}] Complete: {public_url}")
        
        return {
            "variant_index": variant_index,
            "url": public_url,
            "prompt_used": prompt
        }

    except Exception as e:
        logger.error(f"❌ [Variant {variant_index}] Failed: {e}")
        # Propagate error so the Group knows one failed
        raise e

@shared_task(bind=True, name="src.worker.tasks.generate_concept_gallery")
def generate_concept_gallery(self, concept_id: str, visual_cues: str, product_name: str, tagline: str):
    """
    Orchestrator Task: Spawns parallel workers to create multiple design variations.
    """
    logger.info(f"🚀 Starting Gallery Generation for {concept_id}")
    
    # 1. Refine the Prompt (LLM)
    # Since refine_prompt is async, we wrap it here synchronously
    try:
        base_prompt = async_to_sync(prompt_refiner.refine_prompt)(product_name, visual_cues)
    except Exception as e:
        logger.warning(f"Prompt refinement failed, using raw cues: {e}")
        base_prompt = f"Seamless texture of {visual_cues}, packaging design background, 8k"

    # 2. Define Styles / Variations
    # These modifiers ensure the 4 parallel images look different
    styles = [
        "Minimalist, clean matte finish, high key studio lighting",
        "Luxury, rich colors, glossy finish, gold accents, dramatic lighting",
        "Organic, botanical illustration style, textured paper look",
        "Abstract, modern pop-art geometric shapes, vibrant contrast"
    ]
    
    # 3. Create a Celery Group (Parallel Execution)
    # This creates a "Canvas" of 4 independent tasks
    job_group = group(
        generate_single_variant.s(
            concept_id, 
            f"{base_prompt}, {style}", 
            product_name, 
            tagline, 
            i + 1 # Variant Index (1-4)
        ) for i, style in enumerate(styles)
    )
    
    # 4. Dispatch the Group
    async_result = job_group.apply_async()
    
    # Store the Group ID so the Frontend can poll for the *collective* progress
    # In a real DB, you'd save: Project.visual_group_id = async_result.id
    
    return {
        "concept_id": concept_id,
        "group_id": async_result.id,
        "base_prompt": base_prompt,
        "message": f"Dispatched {len(styles)} parallel generation jobs."
    }

@shared_task(name="src.worker.tasks.update_trend_digest")
def update_trend_digest():
    """
    Cron Job: Fetches latest trends from Google/Pinterest 
    and caches them in Redis for 24 hours.
    """
    logger.info("📡 Starting Daily Trend Update...")
    
    try:
        # 1. Fetch Aggregated Data
        digest = trend_aggregator.get_daily_digest()
        
        async def save_history(digest_data):
            async with AsyncSessionLocal() as session:
                # Parse the digest or use the raw list from aggregator
                # For demo, we insert a dummy record
                record = TrendHistory(topic="Yuzu", growth_score=300, source="Google")
                session.add(record)
                await session.commit()
            
        async_to_sync(save_history)(digest)

        # 2. Store in Redis
        # Key: "daily_trend_summary"
        redis_client.set("daily_trend_summary", digest)
        
        logger.info("✅ Trend Digest Updated in Redis.")
        return digest
        
    except Exception as e:
        logger.error(f"❌ Trend Update Failed: {e}")
            # Optimization: Alert the Team
        webhook = settings.SLACK_WEBHOOK_URL
        if webhook:
            requests.post(webhook, json={
                "text": f"🚨 **Trend Sensor Failure**\nError: `{str(e)}`\nCheck Celery logs."
            })
        raise e
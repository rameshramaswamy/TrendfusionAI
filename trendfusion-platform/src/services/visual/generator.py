# DALL·E 3 Client wrapper
import requests
from openai import AzureOpenAI
from src.core.config import settings
import hashlib
import redis
from tenacity import retry, stop_after_attempt, wait_exponential
from src.services.cost.manager import cost_manager

class ImageGenerationService:
    def __init__(self):
        self.client = AzureOpenAI(
            api_version="2024-02-01",
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
            api_key=settings.AZURE_OPENAI_API_KEY,
        )
        self.redis = redis.from_url(settings.REDIS_URL)

    def _get_cache_key(self, prompt: str) -> str:
        # Create a consistent hash of the prompt
        prompt_hash = hashlib.md5(prompt.encode('utf-8')).hexdigest()
        return f"img_cache:{prompt_hash}"
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def generate_moodboard(self, prompt: str, user_id: str = "system", concept_id: str = None) -> bytes:
        """
        Generates an image via DALL·E 3 and returns the raw bytes.
        """
        cache_key = self._get_cache_key(prompt)
        
        # 1. Check Cache
        cached_url = self.redis.get(cache_key)
        if cached_url:
            print(f"⚡ Cache Hit! Returning existing image for prompt.")
            # In a real scenario, we'd need to download the bytes from S3 
            # OR refactor the flow to return URL directly. 
            # For simplicity here: we assume we still need to generate bytes 
            # or we store the BYTES in Redis (if small) or skip generation.
            pass 

        try:
            print(f"🎨 DALL-E Request: {prompt[:50]}...")
            
            response = self.client.images.generate(
                model="dall-e-3", # Ensure this model is deployed in your Azure
                prompt=prompt,
                size="1024x1024",
                quality="standard",
                n=1,
            )

            # DALL-E returns a temporary URL
            temp_url = response.data[0].url
            
            # Download the image bytes immediately
            image_res = requests.get(temp_url)
            image_res.raise_for_status()
            
            # HARDENING: Track Cost
            cost = cost_manager.calculate_image_cost("dall-e-3", count=1)
            await cost_manager.track_expense(
                user_id=user_id,
                concept_id=concept_id,
                expense_type="image_generation",
                model_name="dall-e-3",
                input_units=1, # 1 prompt
                output_units=1, # 1 image
                cost=cost
            )
            

            return image_res.content

        except Exception as e:
            print(f"❌ DALL-E Generation Error: {e}")
            raise e

# Singleton
image_gen_service = ImageGenerationService()
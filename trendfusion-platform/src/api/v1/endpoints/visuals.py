# Endpoints for Async Job submission
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from src.worker.tasks import generate_visual_assets_task

router = APIRouter()

class VisualGenerationRequest(BaseModel):
    concept_id: str
    visual_prompt: str # From Phase 2 output
    product_name: str
    tagline: str

@router.post("/generate-assets")
async def generate_assets(request: VisualGenerationRequest):
    """
    Triggers the Async Celery Task to create the packaging assets.
    """
    # Delay: Pushes job to Redis
    task = generate_visual_assets_task.delay(
        concept_id=request.concept_id,
        prompt=request.visual_prompt,
        product_name=request.product_name,
        tagline=request.tagline
    )
    
    return {
        "task_id": task.id,
        "status": "submitted",
        "message": "Visual generation started. Poll /status for updates."
    }

@router.get("/status/{task_id}")
async def get_status(task_id: str):
    from celery.result import AsyncResult
    task_result = AsyncResult(task_id)
    
    response = {
        "task_id": task_id,
        "status": task_result.status,
    }
    
    if task_result.state == 'PROGRESS':
        response["progress"] = task_result.info.get('progress', 0)
        response["message"] = task_result.info.get('status', '')
    elif task_result.successful():
        response["result"] = task_result.result
        
    return response
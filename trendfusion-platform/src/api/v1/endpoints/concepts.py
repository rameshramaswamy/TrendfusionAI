# POST /generate-concept endpoint
from fastapi import APIRouter, HTTPException, Depends
from src.schemas.concept import ConceptBrief, ConceptOutput
from src.agents.workflows.concept_gen import concept_agent
import asyncio
# In real app, add security dependency: Depends(verify_token)

router = APIRouter()

@router.post("/generate", response_model=ConceptOutput)
async def generate_concept(brief: ConceptBrief):
    max_retries = 2
    last_exception = None

    for attempt in range(max_retries + 1):
        try:
            # Call the Agent
            result = await concept_agent.generate(brief)
            return result
        except Exception as e:
            print(f"⚠️ Generation attempt {attempt + 1} failed: {e}")
            last_exception = e
            # Wait briefly before retrying (exponential backoff not needed for just 2 tries)
            await asyncio.sleep(0.5)
    
    # If we get here, all retries failed
    raise HTTPException(
        status_code=500, 
        detail=f"AI Generation failed after retries. Error: {str(last_exception)}"
    )
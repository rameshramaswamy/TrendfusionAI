import os
import shutil
import tempfile
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from src.services.ingestion.pipeline import ingestion_pipeline

router = APIRouter()

# Helper function to run in background
async def background_ingestion_task(file_path: str, filename: str, metadata: dict):
    try:
        # We process the saved file
        # Note: We need to modify pipeline to accept a path, not just UploadFile
        # (See modification below)
        await ingestion_pipeline.process_file_path(file_path, filename, metadata)
    except Exception as e:
        print(f"Background Ingestion Failed for {filename}: {e}")
    finally:
        # Cleanup temp file
        if os.path.exists(file_path):
            os.remove(file_path)

@router.post("/upload-guidelines")
async def upload_guidelines(
    background_tasks: BackgroundTasks, # <--- Optimization
    file: UploadFile = File(...),
    brand_name: str = Form(...),
    season: str = Form(default="General")
):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only .pdf files are supported")
    
    # 1. Immediate Disk Save (Fast)
    # We must save to disk because UploadFile is closed once this handler returns
    fd, tmp_path = tempfile.mkstemp(suffix=".pdf")
    os.close(fd)
    
    with open(tmp_path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    
    metadata = {"brand": brand_name, "season": season, "type": "guideline"}
    
    # 2. Offload Logic to Background (Async)
    background_tasks.add_task(background_ingestion_task, tmp_path, file.filename, metadata)
    
    # 3. Return immediately
    return {
        "status": "accepted",
        "message": "File accepted for background processing.",
        "filename": file.filename
    }
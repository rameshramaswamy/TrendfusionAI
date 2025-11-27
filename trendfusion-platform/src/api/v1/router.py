
from fastapi import APIRouter
from src.api.v1.endpoints import auth
from src.api.v1.endpoints import auth, ingestion
from src.api.v1.endpoints import auth, ingestion, concepts
api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(ingestion.router, prefix="/ingestion", tags=["ingestion"])
api_router.include_router(concepts.router, prefix="/concepts", tags=["concepts"])

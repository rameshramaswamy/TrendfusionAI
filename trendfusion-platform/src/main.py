from fastapi import FastAPI, Response, status
from sqlalchemy import text
from src.db.session import engine
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse 
from src.api.v1.router import api_router
from src.core.config import settings
from src.core.logging import setup_logging
import structlog
import time
from fastapi import FastAPI, Response, status
from sqlalchemy import text
from src.db.session import engine
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from src.core.limiter import limiter
from src.api.middleware.audit_middleware import AuditMiddleware
from src.core.telemetry import setup_telemetry

# Define Security Headers Middleware
class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        return response
    
# 1. Initialize Logging
setup_logging()
logger = structlog.get_logger()

app = FastAPI(
    title=settings.PROJECT_NAME,
    default_response_class=ORJSONResponse
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
)
setup_telemetry(app)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
# 2. Optimization: CORS Middleware (Security)
# Strictly allow only known frontends
origins = [
    "http://localhost:3000", # Dev Frontend
    "https://platform.trendfusion.com" # Prod Frontend
]
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(AuditMiddleware)
# 3. Optimization: Middleware for Logging & Timing
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    
    # Log structured JSON
    await logger.info(
        "api_call",
        path=request.url.path,
        method=request.method,
        status_code=response.status_code,
        duration=process_time
    )
    return response

app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/health/ready")
async def health_readiness(response: Response): # Note: async def
    """
    Async K8s Readiness Probe
    """
    try:
        # Use valid async context manager for connection
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
        return {"status": "ready", "database": "connected"}
    except Exception as e:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "not_ready", "database": "disconnected", "error": str(e)}
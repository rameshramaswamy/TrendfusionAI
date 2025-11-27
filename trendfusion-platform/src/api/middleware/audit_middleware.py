# Interceptor for Request/Response logging
import time
import json
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import StreamingResponse
from src.services.audit.manager import audit_service
# Ensure you import BackgroundTasks logic if moving to background, 
# but here we call the async service directly for simplicity.

class AuditMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # 1. Start Timer
        start_time = time.time()
        
        # 2. Capture Request Body (Best Effort)
        # Note: In high-throughput streaming endpoints, skip this.
        req_body = {}
        if request.method in ["POST", "PUT"]:
            try:
                # We consume the stream and replace it so the app can read it again
                body_bytes = await request.body()
                req_body = json.loads(body_bytes) if body_bytes else {}
                
                # Reset stream for the actual route handler
                async def receive():
                    return {"type": "http.request", "body": body_bytes}
                request._receive = receive
            except:
                req_body = {"error": "Could not parse body"}

        # 3. Process Request
        response = await call_next(request)
        
        # 4. Calculate Duration
        process_time = (time.time() - start_time) * 1000
        
        # 5. Extract User (if authenticated)
        # Assumes auth middleware ran before this and set request.user or similar
        # For this demo, we check headers or fallback
        user_id = "anonymous" 
        if "authorization" in request.headers:
             # In real app, decode JWT here or access request.state.user
             user_id = "authenticated_user"

        # 6. Capture Response Body
        # WARNING: Consuming response body in middleware adds latency. 
        # For this Enterprise demo, we will log metadata only for standard routes,
        # and skip body logging for binary streams (images).
        resp_body = {}
        if "application/json" in response.headers.get("content-type", ""):
            # Capturing response body in Starlette middleware is complex (StreamingResponse).
            # We skip detailed response body logging in Middleware for performance,
            # trusting the specific Endpoint logic to log critical outputs via calls to AuditService if needed.
            resp_body = {"info": "Response body logging skipped for perf"}
        
        # 7. Async Log Write (Fire and Forget)
        # We assume the event loop handles this without blocking response return too much
        # Ideally, use BackgroundTasks, but Middleware dispatch doesn't accept them easily.
        # We invoke the service awaitable directly.
        await audit_service.log_request(
            user_id=user_id,
            endpoint=str(request.url.path),
            method=request.method,
            input_data=req_body,
            output_data=resp_body,
            status_code=response.status_code,
            process_time=process_time
        )
        
        return response
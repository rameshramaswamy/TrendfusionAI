# Audit Logging Logic (Writes to DB)
import json
from src.db.session import AsyncSessionLocal
from src.db.models.audit import AuditLog

class AuditService:
    async def log_request(self, 
                          user_id: str, 
                          endpoint: str, 
                          method: str, 
                          input_data: dict, 
                          output_data: dict, 
                          status_code: int, 
                          process_time: float):
        """
        Persists the interaction to Postgres.
        """
        async with AsyncSessionLocal() as session:
            try:
                # Truncate large payloads (e.g., base64 images) to save DB space
                input_str = self._safe_serialize(input_data)
                output_str = self._safe_serialize(output_data)

                log_entry = AuditLog(
                    user_id=user_id,
                    endpoint=endpoint,
                    method=method,
                    input_payload=input_str,
                    output_payload=output_str,
                    status_code=status_code,
                    process_time_ms=process_time
                )
                
                session.add(log_entry)
                await session.commit()
                
            except Exception as e:
                # Never crash the main app because auditing failed
                print(f"🚨 Audit Write Failed: {e}")

    def _safe_serialize(self, data: dict) -> str:
        """Helper to serialize JSON safely and truncate huge fields"""
        try:
            # Simple truncation strategy
            text = json.dumps(data)
            if len(text) > 5000:
                return text[:5000] + "...(truncated)"
            return text
        except:
            return str(data)

# Singleton
audit_service = AuditService()
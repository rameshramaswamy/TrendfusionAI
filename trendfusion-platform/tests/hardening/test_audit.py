# Test Audit Logging
import sys
import asyncio
import requests
from pathlib import Path

sys.path.append(str(Path.cwd()))
from src.db.session import AsyncSessionLocal
from src.db.models.audit import AuditLog
from sqlalchemy import select

def test_audit_flow_http():
    print("--- Testing Audit Logging ---")
    
    url = "http://localhost:8000/health"
    print(f"1. Sending request to {url}...")
    try:
        requests.get(url) # This triggers the middleware
    except:
        print("Server not running? (uvicorn src.main:app --reload)")
        return

async def verify_db_log():
    print("2. Verifying Database Entry...")
    async with AsyncSessionLocal() as session:
        # Get the most recent log
        result = await session.execute(
            select(AuditLog).order_by(AuditLog.timestamp.desc()).limit(1)
        )
        log = result.scalars().first()
        
        if log:
            print(f"✅ Audit Found!")
            print(f"   ID: {log.id}")
            print(f"   Endpoint: {log.endpoint}")
            print(f"   Latency: {log.process_time_ms:.2f}ms")
        else:
            print("❌ No audit log found.")

if __name__ == "__main__":
    # 1. Trigger HTTP
    test_audit_flow_http()
    
    # 2. Check DB (Async)
    asyncio.run(verify_db_log())
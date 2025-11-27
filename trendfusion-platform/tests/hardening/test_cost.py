# Test Cost Tracking
import sys
import asyncio
from pathlib import Path

sys.path.append(str(Path.cwd()))
from src.services.cost.manager import cost_manager
from src.db.session import AsyncSessionLocal
from src.db.models.cost import CostLog
from sqlalchemy import select

async def test_cost_tracking():
    print("--- Testing Financial Controls ---")
    
    # 1. Simulate a manual expense (e.g., Background Worker usage)
    print("1. Logging Expense...")
    await cost_manager.track_expense(
        user_id="test_user_01",
        expense_type="llm_inference",
        model_name="gpt-4o",
        input_units=500,
        output_units=200,
        cost=0.0125,
        concept_id="project_alpha"
    )

    # 2. Verify in DB
    print("2. Verifying Ledger...")
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(CostLog).order_by(CostLog.timestamp.desc()).limit(1)
        )
        record = result.scalars().first()
        
        if record:
            print(f"✅ Expense Recorded!")
            print(f"   Model: {record.model_name}")
            print(f"   Cost: ${record.cost_usd}")
        else:
            print("❌ No cost record found.")

if __name__ == "__main__":
    asyncio.run(test_cost_tracking())
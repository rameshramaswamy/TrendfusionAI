import sys
import asyncio
from pathlib import Path

sys.path.append(str(Path.cwd()))

from src.worker.tasks import update_trend_digest
from src.agents.workflows.concept_gen.py import concept_agent
from src.schemas.concept import ConceptBrief

async def test_full_flow():
    print("--- 1. Forcing Trend Update (Simulating Nightly Cron) ---")
    # We call the function directly (synchronously) for testing
    digest = update_trend_digest()
    print(f"✅ Trends Cached: {digest[:50]}...")

    print("\n--- 2. Generating Concept (The Brain) ---")
    brief = ConceptBrief(
        brand_name="TestBrand",
        category="Perfume",
        season="Spring 2025",
        target_audience="Gen Z",
        key_ingredients=[], # Leaving empty to let AI pick from Trends
        price_point="Luxury"
    )

    result = await concept_agent.generate(brief)

    print(f"\n✅ Concept Name: {result.product_name}")
    print(f"📝 Rationale: {result.strategic_rationale}")
    
    # Check if AI mentioned "Yuzu" (from our mock/real trends)
    if "yuzu" in result.strategic_rationale.lower() or "yuzu" in str(result.scent_profile).lower():
        print("\n🎉 SUCCESS: The AI used the Live Trend Data (Yuzu)!")
    else:
        print("\n⚠️ Note: AI didn't pick up the trend this time (try adjusting temperature).")

if __name__ == "__main__":
    asyncio.run(test_full_flow())
from src.db.session import AsyncSessionLocal
from src.db.models.cost import CostLog, ExpenseType

class CostManager:
    def __init__(self):
        # Pricing Table (USD) - Update as per Azure/OpenAI rates
        self.prices = {
            "gpt-4o": {
                "input_1k": 0.005,
                "output_1k": 0.015
            },
            "gpt-3.5-turbo": {
                "input_1k": 0.0005,
                "output_1k": 0.0015
            },
            "dall-e-3": {
                "standard_hd": 0.080, # Per image
                "standard": 0.040
            }
        }

    def calculate_llm_cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        """Calculates cost for text generation."""
        if model not in self.prices:
            return 0.0
        
        rate = self.prices[model]
        input_cost = (input_tokens / 1000) * rate["input_1k"]
        output_cost = (output_tokens / 1000) * rate["output_1k"]
        return round(input_cost + output_cost, 6)

    def calculate_image_cost(self, model: str, count: int = 1, quality: str = "standard") -> float:
        """Calculates cost for image generation."""
        # Simplified logic for demo
        rate = self.prices.get("dall-e-3", {}).get("standard", 0.04)
        return round(count * rate, 4)

    async def track_expense(self, 
                            user_id: str, 
                            expense_type: str, 
                            model_name: str, 
                            input_units: int, 
                            output_units: int, 
                            cost: float,
                            concept_id: str = None):
        """Persist cost to DB."""
        async with AsyncSessionLocal() as session:
            try:
                log = CostLog(
                    user_id=user_id,
                    concept_id=concept_id,
                    expense_type=expense_type,
                    model_name=model_name,
                    input_units=input_units,
                    output_units=output_units,
                    cost_usd=cost
                )
                session.add(log)
                await session.commit()
                print(f"💰 Cost Tracked: ${cost} for {model_name}")
            except Exception as e:
                print(f"🚨 Failed to track cost: {e}")

# Singleton
cost_manager = CostManager()
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum
from sqlalchemy.sql import func
import enum
from src.db.base import Base

class ExpenseType(str, enum.Enum):
    LLM_INFERENCE = "llm_inference"
    IMAGE_GENERATION = "image_generation"
    VECTOR_STORAGE = "vector_storage"

class CostLog(Base):
    __tablename__ = "cost_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    # Context
    user_id = Column(String, index=True)
    concept_id = Column(String, index=True, nullable=True) # Link cost to specific project
    
    # Detail
    expense_type = Column(String) # Enum as String
    model_name = Column(String)   # e.g., "gpt-4o", "dall-e-3"
    
    # Consumption
    input_units = Column(Integer) # Tokens or Count
    output_units = Column(Integer)
    
    # Financials
    cost_usd = Column(Float)
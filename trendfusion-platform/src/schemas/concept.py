# Pydantic models for Concept Inputs/Outputs
from typing import List, Optional
from pydantic import BaseModel, Field

# --- INPUT: The User Brief ---
class ConceptBrief(BaseModel):
    brand_name: str = Field(..., description="The brand to generate for (e.g., 'Dove')")
    category: str = Field(..., description="Product category (e.g., 'Body Wash', 'Scented Candle')")
    season: str = Field(..., description="Target launch season (e.g., 'Fall 2025')")
    target_audience: str = Field("Gen Z", description="Primary demographic")
    key_ingredients: Optional[List[str]] = Field(default=[], description="Must-have ingredients")
    price_point: str = Field("Premium", description="Budget vs Luxury")

# --- OUTPUT: The AI Generated Concept ---
class ConceptOutput(BaseModel):
    product_name: str = Field(..., description="Creative, trademark-able name")
    tagline: str = Field(..., description="Catchy marketing hook")
    description: str = Field(..., description="2-3 sentence evocative description")
    scent_profile: List[str] = Field(..., description="Top/Mid/Base notes or key sensory elements")
    packaging_visual_cues: str = Field(..., description="Detailed description for the Image Gen AI to use later")
    strategic_rationale: str = Field(..., description="Why this fits the brand and season (based on retrieved data)")
# LLM Chain to generate Image Prompts
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from src.services.llm.factory import LLMFactory

class VisualPromptRefiner:
    def __init__(self):
        self.llm = LLMFactory.get_chat_model(temperature=0.7)
        
        # System prompt specifically for Texture Generation
        self.prompt_template = ChatPromptTemplate.from_template(
            """
            You are a 3D Texture Artist. 
            Convert the following Product Concept into a DALL-E 3 prompt for a PACKAGING TEXTURE.
            
            RULES:
            1. The output must be a seamless pattern or abstract background.
            2. NO text, NO logos, NO bottles, NO boxes in the image. 
            3. Focus on: Material (matte/gloss), Lighting (studio/natural), and Ingredients (macro shots).
            4. Start with: "Full frame seamless texture of..."
            
            CONCEPT:
            Name: {product_name}
            Visual Cues: {visual_cues}
            
            DALL-E PROMPT:
            """
        )

    async def refine_prompt(self, product_name: str, visual_cues: str) -> str:
        chain = self.prompt_template | self.llm | StrOutputParser()
        
        refined_prompt = await chain.ainvoke({
            "product_name": product_name, 
            "visual_cues": visual_cues
        })
        
        # Force DALL-E specific keywords for quality
        return f"{refined_prompt}, 8k resolution, highly detailed, professional product photography style"

# Singleton
prompt_refiner = VisualPromptRefiner()
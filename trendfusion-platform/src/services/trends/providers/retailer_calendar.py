import fitz  # PyMuPDF (faster/better than pypdf) - pip install pymupdf
from typing import List, Dict, Any
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from src.services.llm.factory import LLMFactory

class RetailerCalendarProvider:
    def __init__(self):
        self.llm = LLMFactory.get_chat_model(temperature=0) # Deterministic
    
    def parse_calendar_pdf(self, file_path: str, retailer_name: str) -> List[Dict[str, Any]]:
        """
        Extracts key dates from a PDF using AI.
        """
        print(f"📅 Parsing Calendar for {retailer_name}...")
        
        # 1. Extract Raw Text (PyMuPDF)
        # We only read the first 5 pages usually contain the key dates
        raw_text = ""
        try:
            doc = fitz.open(file_path)
            for page in doc[:5]: 
                raw_text += page.get_text()
        except Exception as e:
            print(f"Error reading PDF: {e}")
            return []

        # 2. LLM Extraction
        prompt = ChatPromptTemplate.from_template(
            """
            You are a Retail Supply Chain Expert. Extract key dates from the following text.
            
            RETAILER: {retailer}
            TEXT: 
            {text}
            
            INSTRUCTIONS:
            - Look for: "Submission Deadlines", "Launch Dates", "Holiday Reset", "Planogram Updates".
            - Ignore generic text.
            - Return JSON format: [{{ "event": "Holiday Setup", "date": "2025-10-01", "type": "Deadline" }}]
            """
        )
        
        chain = prompt | self.llm | JsonOutputParser()
        
        try:
            structured_dates = chain.invoke({"retailer": retailer_name, "text": raw_text[:3000]}) # Limit context
            return structured_dates
        except Exception as e:
            print(f"AI Extraction Failed: {e}")
            return []

# Singleton
retailer_calendar_service = RetailerCalendarProvider()
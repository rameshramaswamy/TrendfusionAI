from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from src.services.llm.factory import LLMFactory
from src.services.trends.providers.google_trends import GoogleTrendsProvider

class TrendAggregator:
    def __init__(self):
        self.providers = [GoogleTrendsProvider(use_mock=False)]
        self.seed_keywords = ["skincare ingredients", "perfume notes", "packaging aesthetics"]
        
        # Optimization: Initialize LLM for summarization
        # Use a cheaper model/temperature here if possible
        self.llm = LLMFactory.get_chat_model(temperature=0.3)

    async def analyze_and_summarize(self, raw_trends: list) -> str:
        """
        Uses LLM to clean noise and categorize trends.
        """
        if not raw_trends:
            return "No significant trends detected."

        # Convert list to string for Prompt
        trend_text = "\n".join([f"- {t['topic']} (Growth: {t['growth']}%)" for t in raw_trends])

        prompt = ChatPromptTemplate.from_template(
            """
            You are a Senior Market Analyst. 
            Analyze this raw list of Google Search trends and summarize it for a Product Development team.
            
            RAW DATA:
            {trend_text}
            
            INSTRUCTIONS:
            1. Remove navigational queries (e.g., "best soap near me").
            2. Group remaining trends into categories: [Ingredients], [Aesthetics], [Consumer Needs].
            3. Write a 3-bullet insight summary.
            
            OUTPUT FORMAT:
            --- MARKET INTELLIGENCE ---
            [Summary Bullet 1]
            [Summary Bullet 2]
            
            ### CATEGORIZED OPPORTUNITIES
            **Ingredients:** ...
            **Aesthetics:** ...
            """
        )

        chain = prompt | self.llm | StrOutputParser()
        
        # We invoke this asynchronously
        return await chain.ainvoke({"trend_text": trend_text})

    async def get_daily_digest(self) -> str:
        """
        Async version of get_daily_digest that uses AI analysis.
        """
        all_trends = []
        
        # 1. Collect Raw Data
        for provider in self.providers:
            # existing sync call (keep as is or make async)
            trends = provider.fetch_trends(self.seed_keywords) 
            all_trends.extend(trends)

        # 2. AI Analysis (The Optimization)
        print("🧠 Analyzing trends with AI...")
        try:
            structured_report = await self.analyze_and_summarize(all_trends)
            return structured_report
        except Exception as e:
            print(f"Error in AI analysis: {e}")
            return str(all_trends) # Fallback to raw list

# Singleton
trend_aggregator = TrendAggregator()
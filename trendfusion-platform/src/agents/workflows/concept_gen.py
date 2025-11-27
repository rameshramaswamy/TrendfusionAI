# LangChain/LangGraph logic flow
from operator import itemgetter
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.runnables import RunnablePassthrough
from src.services.llm.factory import LLMFactory
from src.services.rag.vector_db import vector_db_service
from src.agents.prompts.concept_prompts import get_concept_prompt
from src.schemas.concept import ConceptBrief, ConceptOutput
from langchain_community.callbacks import get_openai_callback
from langchain_core.runnables import RunnableLambda
from flashrank import Ranker, RerankRequest
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import redis
from langchain_core.runnables import RunnableLambda
from src.core.config import settings
from langchain_community.callbacks import get_openai_callback
from src.services.cost.manager import cost_manager

class ConceptGeneratorAgent:
    def __init__(self):
        self.llm = LLMFactory.get_chat_model(temperature=0.8) # High creativity
        self.vector_store = vector_db_service.get_vector_store()
        self.retriever = self.vector_store.as_retriever(
            search_type="mmr",
            search_kwargs={
                "k": 4, 
                "fetch_k": 20,
                "lambda_mult": 0.5 
            }
        )
        self.redis_client = redis.from_url(settings.REDIS_URL)

    def _format_docs(self, docs):
        return "\n\n".join(doc.page_content for doc in docs)

    def _get_live_trends(self, _) -> str:
        """
        Retrieves the cached Trend Digest from Redis.
        """
        try:
            cached = self.redis_client.get("daily_trend_summary")
            if cached:
                return cached.decode("utf-8")
            else:
                return "No specific live trends available today."
        except Exception:
            return "Trend service unavailable."
        
    def _generate_expanded_queries(self, inputs: dict) -> list[str]:
        """
        Step 1: Hallucinate synonyms and related terms to improve recall.
        """
        original_query = inputs["query_text"]
        
        # Simple Chain to expand query
        expansion_prompt = ChatPromptTemplate.from_template(
            "You are an AI search optimizer. Generate 3 alternative search queries "
            "based on this user input, focusing on FMCG industry synonyms (e.g., scents, ingredients, trends). "
            "Output only the queries separated by newlines.\n\nInput: {query}"
        )
        chain = expansion_prompt | self.llm | StrOutputParser()
        
        result = chain.invoke({"query": original_query})
        queries = result.strip().split("\n")
        
        # Return unique list including original
        return list(set([original_query] + queries))

    def _retrieval_with_rerank(self, inputs: dict) -> str:
        """
        Step 2 & 3: Retrieve broadly, then Rerank precisely.
        """
        brand = inputs["brand_name"]
        expanded_queries = self._generate_expanded_queries(inputs)
        
        # A. Broad Retrieval (Get top 20 candidates)
        # We search for EACH expanded query and combine results
        raw_docs = []
        for q in expanded_queries:
            docs = self.vector_store.similarity_search(
                q, 
                k=5, 
                filter={"brand": {"$eq": brand}}
            )
            raw_docs.extend(docs)
            
        # Deduplicate docs based on content
        unique_docs = {doc.page_content: doc for doc in raw_docs}.values()
        unique_docs = list(unique_docs)
        
        if not unique_docs:
            return ""

        # B. Rerank (The "Smart" Filter)
        # We compare the Retrieved Docs against the original User Brief (query_text)
        passages = [
            {"id": str(i), "text": doc.page_content, "meta": doc.metadata} 
            for i, doc in enumerate(unique_docs)
        ]
        
        rerank_request = RerankRequest(query=inputs["query_text"], passages=passages)
        results = self.ranker.rerank(rerank_request)
        
        # Take Top 5 highest scored results
        top_results = results[:5]
        
        # Format for context
        final_context = "\n\n".join([r["text"] for r in top_results])
        
        print(f"🔎 Retrieval: Found {len(unique_docs)} raw -> Reranked to top {len(top_results)}")
        return final_context

    def get_chain(self):
        prompt = get_concept_prompt()
        structured_llm = self.llm.with_structured_output(ConceptOutput)

        chain = (
            {
                # Existing RAG Context
                "context": RunnableLambda(self._retrieval_with_rerank),
                
                # NEW: Inject Live Trends
                "trends": RunnableLambda(self._get_live_trends),
                
                # Passthroughs
                "query_text": itemgetter("query_text"),
                "brand_name": itemgetter("brand_name"),
                "category": itemgetter("category"),
                "season": itemgetter("season"),
                "target_audience": itemgetter("target_audience"),
                "ingredients": itemgetter("ingredients"),
                "price_point": itemgetter("price_point"),
            }
            | prompt
            | structured_llm
        )
        return chain
    
    def _dynamic_retrieval(self, inputs: dict):
        """
        Performs retrieval with Hard Metadata Filtering.
        This ensures we ONLY see docs for the specific brand and season.
        """
        brand = inputs["brand_name"]
        season = inputs["season"]
        query = inputs["query_text"]
        
        # Construct Pinecone Filter
        # matches: { "brand": "Dove", "season": "Fall 2025" }
        # We use "$in" or loose matching for season if needed, 
        # but strict matching for Brand is safer.
        filters = {
            "brand": {"$eq": brand} 
        }

        # Direct call to Vector Store instead of using a pre-bound retriever
        # This allows per-request filtering.
        docs = self.vector_store.similarity_search(
            query,
            k=4,
            filter=filters 
        )
        return self._format_docs(docs)

    def get_chain(self):
        prompt = get_concept_prompt()
        structured_llm = self.llm.with_structured_output(ConceptOutput)

        # The Optimized Chain Flow
        chain = (
            {
                # Optimization: Use RunnableLambda for Dynamic Filtering
                "context": RunnableLambda(self._dynamic_retrieval),
                "brand_name": itemgetter("brand_name"),
                "category": itemgetter("category"),
                "season": itemgetter("season"),
                "target_audience": itemgetter("target_audience"),
                "ingredients": itemgetter("ingredients"),
                "price_point": itemgetter("price_point"),
            }
            | prompt
            | structured_llm
        )
        
        return chain
    
    async def generate(self, brief: ConceptBrief, user_id: str = "system") -> ConceptOutput:
        chain = self.get_chain()
        
        # We construct a search query for retrieval
        query_text = f"{brief.brand_name} brand guidelines {brief.season} trends"
        
        inputs = brief.model_dump()
        inputs["query_text"] = query_text
        inputs["ingredients"] = ", ".join(brief.key_ingredients)

        # Optimization: Track Cost
        # HARDENING: Wrap execution to capture tokens
        with get_openai_callback() as cb:
            result = await chain.ainvoke(inputs)
            
            # Async logging
            await cost_manager.track_expense(
                user_id=user_id,
                expense_type="llm_inference",
                model_name="gpt-4o",
                input_units=cb.prompt_tokens,
                output_units=cb.completion_tokens,
                cost=cb.total_cost,
                concept_id=f"{brief.brand_name}_{brief.season}" # conceptual ID
            )

            
        return result

# Singleton
concept_agent = ConceptGeneratorAgent()
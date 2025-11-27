# Pinecone connection logic
import time
from pinecone import Pinecone, ServerlessSpec
from langchain_pinecone import PineconeVectorStore
from src.core.config import settings
from src.services.llm.factory import LLMFactory

class VectorDBService:
    def __init__(self):
        # Initialize the raw Pinecone client
        self.pc = Pinecone(api_key=settings.PINECONE_API_KEY)
        self.index_name = settings.PINECONE_INDEX_NAME
        self.embeddings = LLMFactory.get_embeddings_model()

    def ensure_index_exists(self):
        """
        Checks if the index exists. If not, creates it.
        (Useful for Dev environments; in Prod, use Terraform).
        """
        existing_indexes = [i.name for i in self.pc.list_indexes()]
        
        if self.index_name not in existing_indexes:
            print(f"Creating Pinecone Index: {self.index_name}...")
            self.pc.create_index(
                name=self.index_name,
                dimension=3072, # Matches text-embedding-3-large
                metric="cosine",
                spec=ServerlessSpec(cloud="aws", region="us-east-1")
            )
            # Wait for eventual consistency
            while not self.pc.describe_index(self.index_name).status["ready"]:
                time.sleep(1)

    def get_vector_store(self) -> PineconeVectorStore:
        """
        Returns the LangChain VectorStore object ready for RAG.
        """
        return PineconeVectorStore(
            index_name=self.index_name,
            embedding=self.embeddings,
            pinecone_api_key=settings.PINECONE_API_KEY
        )

# Singleton instance
vector_db_service = VectorDBService()
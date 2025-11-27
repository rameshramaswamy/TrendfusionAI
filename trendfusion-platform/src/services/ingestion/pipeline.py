# The ETL manager
import os
import shutil
import tempfile
from fastapi import UploadFile
from langchain_community.document_loaders import PyPDFLoader
from src.services.ingestion.chunker import DocumentChunker
from src.services.rag.vector_db import vector_db_service
import re
class IngestionPipeline:
    def __init__(self):
        self.chunker = DocumentChunker()
        self.vector_store = vector_db_service.get_vector_store()

    def _clean_text(self, text: str) -> str:
        """
        Optimization: Sanitizes PDF text artifacts.
        """
        # 1. Replace zero-width spaces / null bytes
        text = text.replace("\x00", "").replace("\u0000", "")
        
        # 2. Fix hyphenated words at line breaks (e.g., "Ingre-\ndient" -> "Ingredient")
        text = re.sub(r'(\w+)-\n(\w+)', r'\1\2', text)
        
        # 3. Collapse multiple spaces/newlines into single space
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    async def process_pdf(self,  file_path: str, original_filename: str, metadata: dict):
        """
        Main pipeline flow:
        1. Save UploadFile to Temp
        2. Parse PDF -> Text
        3. Chunk Text
        4. Embed & Upsert to Pinecone
        5. Cleanup
        """


        try:
            # 2. Load PDF
            loader = PyPDFLoader(file_path)
            raw_docs = loader.load()

            # 3. Add Metadata (e.g., {"brand": "Dove", "year": "2025"})
            cleaned_docs = []
            for doc in raw_docs:
                # APPLY CLEANING HERE
                doc.page_content = self._clean_text(doc.page_content)
                
                doc.metadata.update(metadata)
                doc.metadata["source"] = original_filename
                cleaned_docs.append(doc)

            # 4. Split into chunks
            chunked_docs = self.chunker.split_documents(cleaned_docs)
            print(f"Processing {len(chunked_docs)} chunks for {file.filename}...")

            # 5. Store in Pinecone (Batching handled by LangChain)
            # This automatically calculates embeddings via Azure OpenAI
            self.vector_store.add_documents(chunked_docs)
            
            return {
                "status": "success", 
                "filename": file.filename, 
                "chunks_ingested": len(chunked_docs)
            }

        except Exception as e:
            print(f"Error processing PDF: {e}")
            raise e
        
        finally:
            # 6. Cleanup temp file
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

# Singleton
ingestion_pipeline = IngestionPipeline()
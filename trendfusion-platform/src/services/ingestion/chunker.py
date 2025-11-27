# Text splitting logic
from langchain_text_splitters import RecursiveCharacterTextSplitter

class DocumentChunker:
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Splits text based on GPT-4 token limits.
        chunk_size: Target size of each chunk (tokens).
        chunk_overlap: Overlap to maintain context between chunks.
        """
        self.splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
            model_name="gpt-4",
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", " ", ""] # Try to split on paragraphs first
        )

    def split_documents(self, documents: list):
        """
        Takes raw Loader documents and returns chunked documents.
        """
        return self.splitter.split_documents(documents)
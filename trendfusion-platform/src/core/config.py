
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "TrendFusion AI"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api/v1"
    
    # Security / Auth0
    AUTH0_DOMAIN: str = "your-domain.auth0.com"
    AUTH0_API_AUDIENCE: str = "https://api.trendfusion.com"
    
    # Database
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "changeme"
    POSTGRES_DB: str = "trendfusion"

    # --- AI: Azure OpenAI ---
    # We use Azure for Enterprise security/compliance
    AZURE_OPENAI_API_KEY: str = "dummy_key"
    AZURE_OPENAI_ENDPOINT: str = "https://your-resource.openai.azure.com/"
    AZURE_OPENAI_API_VERSION: str = "2024-02-15-preview"
    
    # Deployment Names (Map these to what you created in Azure Portal)
    AZURE_DEPLOYMENT_NAME_GPT4: str = "gpt-4o"
    AZURE_DEPLOYMENT_NAME_EMBEDDINGS: str = "text-embedding-3-large"
    
    # --- AI: Pinecone (Vector DB) ---
    PINECONE_API_KEY: str = "dummy_pinecone_key"
    PINECONE_INDEX_NAME: str = "trendfusion-index"

    REDIS_URL: str = "redis://localhost:6379/0"
    
    # --- Storage: AWS S3 ---
    AWS_ACCESS_KEY_ID: str = "dummy_access"
    AWS_SECRET_ACCESS_KEY: str = "dummy_secret"
    AWS_REGION: str = "us-east-1"
    S3_BUCKET_NAME: str = "trendfusion-assets"

    class Config:
        env_file = ".env"

settings = Settings()

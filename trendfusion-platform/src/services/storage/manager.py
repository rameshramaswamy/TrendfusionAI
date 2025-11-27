# S3/Azure Blob Adapter
import os
import boto3
from botocore.exceptions import NoCredentialsError
from src.core.config import settings
import io
from PIL import Image

class StorageService:
    def __init__(self):
        self.bucket_name = settings.S3_BUCKET_NAME
        self.region = settings.AWS_REGION
        
        # Initialize S3 Client
        # If no keys provided, boto3 looks for env vars or ~/.aws/credentials
        try:
            self.s3 = boto3.client(
                's3',
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=self.region
            )
            self.mode = "S3"
        except Exception:
            print("⚠️ AWS Credentials not found. Switching to Local Storage Mode.")
            self.mode = "LOCAL"

    def optimize_and_upload(self, image_data: bytes, file_key: str) -> str:
        """
        Optimization: Converts PNG to WebP before upload.
        Reduces size from ~3MB to ~200KB.
        """
        try:
            # 1. Load Image
            img = Image.open(io.BytesIO(image_data))
            
            # 2. Convert to WebP
            buffer = io.BytesIO()
            img.save(buffer, format="WEBP", quality=85)
            webp_data = buffer.getvalue()
            
            # 3. Change extension in key
            file_key = file_key.rsplit('.', 1)[0] + ".webp"
            
            # 4. Upload optimized bytes
            return self.upload_image_bytes(webp_data, file_key, content_type="image/webp")
            
        except Exception as e:
            print(f"⚠️ Optimization failed, uploading original: {e}")
            return self.upload_image_bytes(image_data, file_key)

    def upload_image_bytes(self, image_data: bytes, file_key: str, content_type: str = "image/png") -> str:
        """
        Uploads raw bytes to S3 and returns the public URL.
        """
        if self.mode == "LOCAL":
            # Fallback for local testing without AWS
            local_path = f"temp/{file_key}"
            os.makedirs(os.path.dirname(local_path), exist_ok=True)
            with open(local_path, "wb") as f:
                f.write(image_data)
            return f"file://{os.path.abspath(local_path)}"

        try:
            self.s3.put_object(
                Bucket=self.bucket_name,
                Key=file_key,
                Body=image_data,
                ContentType=content_type,
                ACL='public-read' # Ensure Bucket Settings allow ACLs, or use Presigned URLs
            )
            
            # Construct Public URL (Standard S3 Format)
            return f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{file_key}"
        
        except Exception as e:
            print(f"❌ S3 Upload Error: {e}")
            raise e

# Singleton
storage_service = StorageService()
import os
import uuid
from typing import Optional
from io import BytesIO
from PIL import Image
import boto3
import cloudinary
import cloudinary.uploader
from fastapi import UploadFile, HTTPException
from app.core.config import settings

class StorageService:
    """Unified storage service supporting local, AWS S3, and Cloudinary"""
    
    def __init__(self):
        self.storage_type = settings.STORAGE_TYPE
        self.provider = settings.CLOUD_STORAGE_PROVIDER
        
        if self.storage_type == "cloud":
            if self.provider == "aws":
                self._init_aws()
            elif self.provider == "cloudinary":
                self._init_cloudinary()
    
    def _init_aws(self):
        """Initialize AWS S3 client"""
        try:
            self.s3_client = boto3.client(
                's3',
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_REGION
            )
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to initialize AWS S3: {str(e)}"
            )
    
    def _init_cloudinary(self):
        """Initialize Cloudinary"""
        try:
            cloudinary.config(
                cloud_name=settings.CLOUDINARY_CLOUD_NAME,
                api_key=settings.CLOUDINARY_API_KEY,
                api_secret=settings.CLOUDINARY_API_SECRET
            )
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to initialize Cloudinary: {str(e)}"
            )
    
    def upload_image(self, file: UploadFile) -> str:
        """Upload image and return URL"""
        if self.storage_type == "local":
            return self._upload_local(file)
        elif self.storage_type == "cloud":
            if self.provider == "aws":
                return self._upload_aws(file)
            elif self.provider == "cloudinary":
                return self._upload_cloudinary(file)
        
        raise HTTPException(
            status_code=500,
            detail="Invalid storage configuration"
        )
    
    def _upload_local(self, file: UploadFile) -> str:
        """Upload to local storage (development only)"""
        try:
            # Ensure upload directory exists
            os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
            
            # Generate unique filename
            file_extension = file.filename.split('.')[-1] if '.' in file.filename else 'jpg'
            filename = f"{uuid.uuid4()}.{file_extension}"
            file_path = os.path.join(settings.UPLOAD_DIR, filename)
            
            # Process and save image
            image_data = file.file.read()
            image = Image.open(BytesIO(image_data))
            
            # Resize if too large
            if image.size[0] > 1920 or image.size[1] > 1080:
                image.thumbnail((1920, 1080), Image.Resampling.LANCZOS)
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Save image
            image.save(file_path, format='JPEG', quality=85)
            
            return f"/uploads/{filename}"
        
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to save image locally: {str(e)}"
            )
    
    def _upload_aws(self, file: UploadFile) -> str:
        """Upload to AWS S3"""
        try:
            # Generate unique filename
            file_extension = file.filename.split('.')[-1] if '.' in file.filename else 'jpg'
            filename = f"issues/{uuid.uuid4()}.{file_extension}"
            
            # Read and process image
            image_data = file.file.read()
            image = Image.open(BytesIO(image_data))
            
            # Resize if too large
            if image.size[0] > 1920 or image.size[1] > 1080:
                image.thumbnail((1920, 1080), Image.Resampling.LANCZOS)
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Save to BytesIO
            output = BytesIO()
            image.save(output, format='JPEG', quality=85)
            output.seek(0)
            
            # Upload to S3
            self.s3_client.upload_fileobj(
                output,
                settings.AWS_S3_BUCKET,
                filename,
                ExtraArgs={
                    'ContentType': 'image/jpeg',
                    'ACL': 'public-read'  # Make images publicly accessible
                }
            )
            
            return f"https://{settings.AWS_S3_BUCKET}.s3.{settings.AWS_REGION}.amazonaws.com/{filename}"
        
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to upload to AWS S3: {str(e)}"
            )
    
    def _upload_cloudinary(self, file: UploadFile) -> str:
        """Upload to Cloudinary"""
        try:
            # Read image data
            image_data = file.file.read()
            
            # Upload to Cloudinary
            result = cloudinary.uploader.upload(
                image_data,
                folder="aegis-ai/issues",
                transformation=[
                    {'width': 1920, 'height': 1080, 'crop': 'limit'},
                    {'quality': 'auto:good'},
                    {'format': 'auto'}
                ]
            )
            
            return result['secure_url']
        
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to upload to Cloudinary: {str(e)}"
            )
    
    def delete_image(self, image_url: str) -> bool:
        """Delete image from storage"""
        try:
            if self.storage_type == "local":
                return self._delete_local(image_url)
            elif self.storage_type == "cloud":
                if self.provider == "aws":
                    return self._delete_aws(image_url)
                elif self.provider == "cloudinary":
                    return self._delete_cloudinary(image_url)
            
            return False
        
        except Exception as e:
            print(f"Failed to delete image: {str(e)}")
            return False
    
    def _delete_local(self, image_url: str) -> bool:
        """Delete local image"""
        try:
            filename = image_url.replace("/uploads/", "")
            file_path = os.path.join(settings.UPLOAD_DIR, filename)
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except Exception:
            return False
    
    def _delete_aws(self, image_url: str) -> bool:
        """Delete from AWS S3"""
        try:
            # Extract key from URL
            key = image_url.split(f"{settings.AWS_S3_BUCKET}.s3.{settings.AWS_REGION}.amazonaws.com/")[-1]
            self.s3_client.delete_object(Bucket=settings.AWS_S3_BUCKET, Key=key)
            return True
        except Exception:
            return False
    
    def _delete_cloudinary(self, image_url: str) -> bool:
        """Delete from Cloudinary"""
        try:
            # Extract public_id from URL
            public_id = image_url.split('/')[-1].split('.')[0]
            cloudinary.uploader.destroy(f"aegis-ai/issues/{public_id}")
            return True
        except Exception:
            return False

# Global storage service instance
storage_service = StorageService()


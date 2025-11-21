import torch
import torch.nn as nn
import torchvision.transforms as transforms
from PIL import Image
import requests
from io import BytesIO
from typing import Dict, Any
import numpy as np
from app.models.database_models import IssueType

class IssueClassifier(nn.Module):
    """Simple CNN for issue classification"""
    
    def __init__(self, num_classes: int = 4):
        super(IssueClassifier, self).__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 32, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2, 2),
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2, 2),
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2, 2),
        )
        self.classifier = nn.Sequential(
            nn.AdaptiveAvgPool2d((4, 4)),
            nn.Flatten(),
            nn.Linear(128 * 4 * 4, 256),
            nn.ReLU(),
            nn.Dropout(0.5),
            nn.Linear(256, num_classes)
        )
    
    def forward(self, x):
        x = self.features(x)
        x = self.classifier(x)
        return x

# Global model instance
model = None
transform = None

def load_model():
    """Load the trained model"""
    global model, transform
    
    if model is None:
        model = IssueClassifier(num_classes=4)
        # In production, load from actual trained model
        # model.load_state_dict(torch.load('path/to/model.pth'))
        model.eval()
        
        # Define image transforms
        transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])

def preprocess_image(image_url: str) -> torch.Tensor:
    """Download and preprocess image from URL"""
    try:
        response = requests.get(image_url, timeout=10)
        response.raise_for_status()
        
        image = Image.open(BytesIO(response.content))
        image = image.convert('RGB')
        
        if transform:
            image_tensor = transform(image)
            return image_tensor.unsqueeze(0)  # Add batch dimension
        else:
            raise ValueError("Model not loaded")
    
    except Exception as e:
        raise ValueError(f"Failed to preprocess image: {str(e)}")

def classify_issue(image_url: str) -> Dict[str, Any]:
    """
    Classify an issue from image URL
    Returns prediction with confidence score
    """
    global model
    
    if model is None:
        load_model()
    
    try:
        # Preprocess image
        image_tensor = preprocess_image(image_url)
        
        # Make prediction
        with torch.no_grad():
            outputs = model(image_tensor)
            probabilities = torch.softmax(outputs, dim=1)
            confidence, predicted = torch.max(probabilities, 1)
            
            # Map prediction to issue type
            issue_types = [IssueType.POTHOLE, IssueType.BROKEN_STREETLIGHT, 
                          IssueType.DAMAGED_SIDEWALK, IssueType.OTHER]
            predicted_type = issue_types[predicted.item()]
            confidence_score = confidence.item()
        
        return {
            'predicted_type': predicted_type,
            'confidence': confidence_score,
            'all_probabilities': {
                issue_type.value: prob.item() 
                for issue_type, prob in zip(issue_types, probabilities[0])
            }
        }
    
    except Exception as e:
        # Fallback to default classification
        return {
            'predicted_type': IssueType.OTHER,
            'confidence': 0.0,
            'error': str(e)
        }

# For async usage in FastAPI
async def classify_issue_async(image_url: str) -> Dict[str, Any]:
    """Async wrapper for issue classification"""
    import asyncio
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, classify_issue, image_url)


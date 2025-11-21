#!/usr/bin/env python3
"""
Demo training script for Chicago infrastructure issue classification
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset
import torchvision.transforms as transforms
from PIL import Image
import os
import json
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import matplotlib.pyplot as plt

class DemoDataset(Dataset):
    """Demo dataset for infrastructure issue images"""
    
    def __init__(self, image_paths, labels, transform=None):
        self.image_paths = image_paths
        self.labels = labels
        self.transform = transform
    
    def __len__(self):
        return len(self.image_paths)
    
    def __getitem__(self, idx):
        # For demo, create random images
        image = Image.new('RGB', (224, 224), color=(128, 128, 128))
        label = self.labels[idx]
        
        if self.transform:
            image = self.transform(image)
        
        return image, label

class DemoClassifier(nn.Module):
    """Simple CNN for demo infrastructure issue classification"""
    
    def __init__(self, num_classes=4):
        super(DemoClassifier, self).__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 32, kernel_size=3, padding=1),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),
            
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),
            
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.ReLU(inplace=True),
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

def load_demo_data(data_dir):
    """Load demo data"""
    image_paths = []
    labels = []
    
    class_names = ['pothole', 'broken_streetlight', 'damaged_sidewalk', 'other']
    class_to_idx = {name: idx for idx, name in enumerate(class_names)}
    
    for class_name in class_names:
        class_dir = os.path.join(data_dir, class_name)
        if not os.path.exists(class_dir):
            continue
            
        for filename in os.listdir(class_dir):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                image_path = os.path.join(class_dir, filename)
                image_paths.append(image_path)
                labels.append(class_to_idx[class_name])
    
    return image_paths, labels

def train_demo_model(model, train_loader, val_loader, num_epochs=10, device='cpu'):
    """Train the demo model"""
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    
    train_losses = []
    val_losses = []
    train_accuracies = []
    val_accuracies = []
    
    for epoch in range(num_epochs):
        # Training phase
        model.train()
        train_loss = 0.0
        train_correct = 0
        train_total = 0
        
        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)
            
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            
            train_loss += loss.item()
            _, predicted = torch.max(outputs.data, 1)
            train_total += labels.size(0)
            train_correct += (predicted == labels).sum().item()
        
        # Validation phase
        model.eval()
        val_loss = 0.0
        val_correct = 0
        val_total = 0
        
        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(device), labels.to(device)
                outputs = model(images)
                loss = criterion(outputs, labels)
                
                val_loss += loss.item()
                _, predicted = torch.max(outputs.data, 1)
                val_total += labels.size(0)
                val_correct += (predicted == labels).sum().item()
        
        # Calculate metrics
        train_loss /= len(train_loader)
        val_loss /= len(val_loader)
        train_acc = 100 * train_correct / train_total
        val_acc = 100 * val_correct / val_total
        
        train_losses.append(train_loss)
        val_losses.append(val_loss)
        train_accuracies.append(train_acc)
        val_accuracies.append(val_acc)
        
        print(f'Epoch [{epoch+1}/{num_epochs}]')
        print(f'Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.2f}%')
        print(f'Val Loss: {val_loss:.4f}, Val Acc: {val_acc:.2f}%')
        print('-' * 50)
    
    return {
        'train_losses': train_losses,
        'val_losses': val_losses,
        'train_accuracies': train_accuracies,
        'val_accuracies': val_accuracies
    }

def main():
    """Main demo training function"""
    print("Starting demo training for Chicago infrastructure issue classification...")
    
    # Set device
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f'Using device: {device}')
    
    # Data paths
    data_dir = 'data'
    models_dir = 'models'
    
    # Create models directory
    os.makedirs(models_dir, exist_ok=True)
    
    # Load data
    print("Loading demo data...")
    image_paths, labels = load_demo_data(data_dir)
    
    if len(image_paths) == 0:
        print("No data found! Please run python simple_dataset.py first.")
        return
    
    print(f"Loaded {len(image_paths)} demo images")
    
    # Split data (without stratification for small dataset)
    train_paths, val_paths, train_labels, val_labels = train_test_split(
        image_paths, labels, test_size=0.3, random_state=42
    )
    
    print(f"Train: {len(train_paths)}, Val: {len(val_paths)}")
    
    # Define transforms
    train_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    
    val_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    
    # Create datasets
    train_dataset = DemoDataset(train_paths, train_labels, train_transform)
    val_dataset = DemoDataset(val_paths, val_labels, val_transform)
    
    # Create data loaders
    train_loader = DataLoader(train_dataset, batch_size=4, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=4, shuffle=False)
    
    # Create model
    model = DemoClassifier(num_classes=4).to(device)
    
    # Train model
    print("Starting demo training...")
    history = train_demo_model(model, train_loader, val_loader, num_epochs=5, device=device)
    
    # Save model
    torch.save(model.state_dict(), os.path.join(models_dir, 'demo_issue_classifier.pth'))
    print(f"Demo model saved to {models_dir}/demo_issue_classifier.pth")
    
    # Save training history
    with open(os.path.join(models_dir, 'demo_training_history.json'), 'w') as f:
        json.dump(history, f, indent=2)
    
    print("\nDemo training completed!")
    print("This is a demonstration model for the Chicago infrastructure issue classification system.")
    print("For production use, replace with real infrastructure images and train for more epochs.")

if __name__ == "__main__":
    main()

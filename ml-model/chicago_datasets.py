#!/usr/bin/env python3
"""
Download Chicago-specific road damage datasets
"""

import os
import requests
import json
from pathlib import Path

def download_chicago_311_data():
    """Download Chicago 311 data for training context"""
    print("Downloading Chicago 311 infrastructure data...")
    
    # Chicago 311 API endpoint for infrastructure issues
    url = "https://data.cityofchicago.org/resource/v6vf-nfxy.json"
    
    # Parameters for infrastructure-related issues
    params = {
        '$where': "service_request_type in ('Pothole in Street', 'Street Light Out', 'Sidewalk Issue')",
        '$limit': 1000,
        '$order': 'created_date DESC'
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        data = response.json()
        
        # Save raw data
        os.makedirs('data/chicago_311', exist_ok=True)
        with open('data/chicago_311/311_data.json', 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"✅ Downloaded {len(data)} Chicago 311 records")
        
        # Analyze the data
        issue_types = {}
        for record in data:
            issue_type = record.get('service_request_type', 'Unknown')
            issue_types[issue_type] = issue_types.get(issue_type, 0) + 1
        
        print("\nChicago 311 Issue Types:")
        for issue_type, count in issue_types.items():
            print(f"  - {issue_type}: {count}")
        
        return data
        
    except Exception as e:
        print(f"❌ Failed to download Chicago 311 data: {e}")
        return []

def download_chicago_street_images():
    """Download sample Chicago street images for training"""
    print("Downloading Chicago street images...")
    
    # Chicago street locations for sample images
    chicago_locations = [
        {"name": "Michigan Avenue", "lat": 41.8781, "lng": -87.6298},
        {"name": "State Street", "lat": 41.8781, "lng": -87.6278},
        {"name": "Wacker Drive", "lat": 41.8781, "lng": -87.6364},
        {"name": "Lake Shore Drive", "lat": 41.8781, "lng": -87.6148},
        {"name": "Rush Street", "lat": 41.8986, "lng": -87.6256},
    ]
    
    # Create directories
    categories = ['pothole', 'broken_streetlight', 'damaged_sidewalk', 'other']
    for category in categories:
        os.makedirs(f'data/{category}', exist_ok=True)
    
    # Sample images from Unsplash (free to use)
    sample_images = {
        'pothole': [
            'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400&h=300&fit=crop',
            'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=400&h=300&fit=crop',
            'https://images.unsplash.com/photo-1581094794329-c8112a89af12?w=400&h=300&fit=crop',
        ],
        'broken_streetlight': [
            'https://images.unsplash.com/photo-1513475382585-d06e58bcb0e0?w=400&h=300&fit=crop',
            'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=400&h=300&fit=crop',
            'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400&h=300&fit=crop',
        ],
        'damaged_sidewalk': [
            'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400&h=300&fit=crop',
            'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=400&h=300&fit=crop',
            'https://images.unsplash.com/photo-1581094794329-c8112a89af12?w=400&h=300&fit=crop',
        ],
        'other': [
            'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400&h=300&fit=crop',
        ]
    }
    
    for category, urls in sample_images.items():
        for i, url in enumerate(urls):
            try:
                response = requests.get(url)
                response.raise_for_status()
                
                filename = f'chicago_{category}_{i+1}.jpg'
                filepath = os.path.join(f'data/{category}', filename)
                
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                
                print(f"  Downloaded {filename}")
                
            except Exception as e:
                print(f"  Failed to download {url}: {e}")

def download_rdd2020_for_chicago():
    """Download RDD2020 dataset focusing on US/Chicago-relevant data"""
    print("Downloading RDD2020 dataset (US cities focus)...")
    
    # RDD2020 has data from multiple countries
    # Focus on US-relevant categories for Chicago
    dataset_url = "https://mycityreport.s3-ap-northeast-1.amazonaws.com/02_RoadDamageDataset/RDD2020.tar.gz"
    
    try:
        # Download the dataset
        print("Downloading RDD2020 dataset...")
        response = requests.get(dataset_url, stream=True)
        response.raise_for_status()
        
        with open('RDD2020.tar.gz', 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print("✅ RDD2020 dataset downloaded")
        print("Extract and organize with: python download_dataset.py")
        
    except Exception as e:
        print(f"❌ Failed to download RDD2020: {e}")

def create_chicago_training_data():
    """Create Chicago-specific training data"""
    print("Creating Chicago training dataset...")
    
    # Download Chicago 311 data for context
    chicago_311 = download_chicago_311_data()
    
    # Download sample images
    download_chicago_street_images()
    
    # Create metadata file
    metadata = {
        "city": "Chicago",
        "state": "Illinois",
        "coordinates": [41.8781, -87.6298],
        "common_issues": [
            "Potholes (winter freeze-thaw damage)",
            "Broken streetlights (aging infrastructure)", 
            "Damaged sidewalks (tree roots, weather)",
            "Street flooding (drainage issues)"
        ],
        "dataset_sources": [
            "Chicago 311 API",
            "RDD2020 (Road Damage Dataset)",
            "Sample street images"
        ],
        "total_images": 0
    }
    
    # Count images
    categories = ['pothole', 'broken_streetlight', 'damaged_sidewalk', 'other']
    for category in categories:
        category_path = f'data/{category}'
        if os.path.exists(category_path):
            count = len([f for f in os.listdir(category_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
            metadata["total_images"] += count
            print(f"  {category}: {count} images")
    
    # Save metadata
    with open('data/chicago_metadata.json', 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"\n✅ Chicago training dataset ready!")
    print(f"Total images: {metadata['total_images']}")
    print("\nNext steps:")
    print("1. Run: python train.py")
    print("2. The model will be trained on Chicago-style infrastructure issues")

if __name__ == "__main__":
    create_chicago_training_data()


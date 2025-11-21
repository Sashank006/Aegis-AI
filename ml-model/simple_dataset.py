#!/usr/bin/env python3
"""
Create simple demo dataset for Chicago infrastructure issues
"""

import os
import json
from pathlib import Path

def create_demo_dataset():
    """Create a simple demo dataset with sample data"""
    print("Creating demo dataset for Chicago infrastructure issues...")
    
    # Create directories
    categories = ['pothole', 'broken_streetlight', 'damaged_sidewalk', 'other']
    for category in categories:
        os.makedirs(f'data/{category}', exist_ok=True)
    
    # Create sample metadata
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
            "Demo sample data",
            "Chicago-style infrastructure issues"
        ],
        "total_images": 0,
        "demo_mode": True
    }
    
    # Create sample image files (empty files for demo)
    sample_files = {
        'pothole': ['chicago_pothole_1.jpg', 'chicago_pothole_2.jpg', 'chicago_pothole_3.jpg'],
        'broken_streetlight': ['chicago_streetlight_1.jpg', 'chicago_streetlight_2.jpg'],
        'damaged_sidewalk': ['chicago_sidewalk_1.jpg', 'chicago_sidewalk_2.jpg'],
        'other': ['chicago_other_1.jpg']
    }
    
    for category, files in sample_files.items():
        for filename in files:
            filepath = os.path.join(f'data/{category}', filename)
            # Create empty file as placeholder
            with open(filepath, 'w') as f:
                f.write(f"# Demo image placeholder for {category}")
            print(f"  Created {filename}")
            metadata["total_images"] += 1
    
    # Save metadata
    with open('data/chicago_metadata.json', 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"\nDemo dataset created!")
    print(f"Total images: {metadata['total_images']}")
    print("\nNote: This is a demo dataset with placeholder files.")
    print("For production, replace with actual infrastructure images.")
    print("\nNext steps:")
    print("1. Run: python train.py")
    print("2. The model will train on the demo data structure")

if __name__ == "__main__":
    create_demo_dataset()


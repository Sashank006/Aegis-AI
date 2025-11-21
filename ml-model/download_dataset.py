#!/usr/bin/env python3
"""
Download and prepare road damage datasets for training
"""

import os
import requests
import tarfile
import zipfile
from pathlib import Path
import shutil

def download_file(url, filename):
    """Download file with progress bar"""
    print(f"Downloading {filename}...")
    response = requests.get(url, stream=True)
    response.raise_for_status()
    
    total_size = int(response.headers.get('content-length', 0))
    downloaded = 0
    
    with open(filename, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)
                if total_size > 0:
                    percent = (downloaded / total_size) * 100
                    print(f"\rProgress: {percent:.1f}%", end='', flush=True)
    
    print(f"\nDownloaded {filename}")

def extract_archive(archive_path, extract_to):
    """Extract archive file"""
    print(f"Extracting {archive_path}...")
    
    if archive_path.endswith('.tar.gz'):
        with tarfile.open(archive_path, 'r:gz') as tar:
            tar.extractall(extract_to)
    elif archive_path.endswith('.zip'):
        with zipfile.ZipFile(archive_path, 'r') as zip_ref:
            zip_ref.extractall(extract_to)
    
    print(f"Extracted to {extract_to}")

def organize_rdd2020_dataset(dataset_path):
    """Organize RDD2020 dataset into our format for Chicago-style infrastructure"""
    print("Organizing RDD2020 dataset for Chicago infrastructure...")
    
    # Create our directory structure
    output_dirs = {
        'pothole': 'data/pothole',
        'broken_streetlight': 'data/broken_streetlight', 
        'damaged_sidewalk': 'data/damaged_sidewalk',
        'other': 'data/other'
    }
    
    for dir_path in output_dirs.values():
        os.makedirs(dir_path, exist_ok=True)
    
    # RDD2020 has these categories (common in US cities like Chicago):
    # D00: Longitudinal Crack (common on Chicago streets)
    # D10: Transverse Crack (winter freeze-thaw damage)
    # D20: Alligator Crack (leads to potholes)
    # D40: Pothole (Chicago's biggest problem!)
    
    # Map RDD2020 categories to Chicago infrastructure issues
    category_mapping = {
        'D00': 'damaged_sidewalk',  # Longitudinal cracks on sidewalks
        'D10': 'damaged_sidewalk',  # Transverse cracks from freeze-thaw
        'D20': 'pothole',           # Alligator cracks become potholes
        'D40': 'pothole'            # Direct potholes (Chicago's specialty!)
    }
    
    # Process each country's data
    countries = ['China_Drone', 'China_MotorBike', 'Czech', 'India', 'Japan']
    
    for country in countries:
        country_path = os.path.join(dataset_path, country)
        if not os.path.exists(country_path):
            continue
            
        print(f"Processing {country} data...")
        
        # Process images
        images_dir = os.path.join(country_path, 'images')
        if os.path.exists(images_dir):
            for img_file in os.listdir(images_dir):
                if img_file.lower().endswith(('.jpg', '.jpeg', '.png')):
                    # Extract category from filename (e.g., 00000_D00_000000.jpg)
                    parts = img_file.split('_')
                    if len(parts) >= 2:
                        category_code = parts[1]
                        if category_code in category_mapping:
                            target_category = category_mapping[category_code]
                            
                            # Copy image to our organized structure
                            src_path = os.path.join(images_dir, img_file)
                            dst_path = os.path.join(output_dirs[target_category], f"{country}_{img_file}")
                            shutil.copy2(src_path, dst_path)

def create_sample_dataset():
    """Create a small sample dataset for demo purposes"""
    print("Creating sample dataset for demo...")
    
    # Create directories
    categories = ['pothole', 'broken_streetlight', 'damaged_sidewalk', 'other']
    for category in categories:
        os.makedirs(f'data/{category}', exist_ok=True)
    
    # Download some sample images from the internet
    sample_urls = {
        'pothole': [
            'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400',
            'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=400',
        ],
        'broken_streetlight': [
            'https://images.unsplash.com/photo-1513475382585-d06e58bcb0e0?w=400',
            'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=400',
        ],
        'damaged_sidewalk': [
            'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400',
            'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=400',
        ],
        'other': [
            'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400',
        ]
    }
    
    for category, urls in sample_urls.items():
        for i, url in enumerate(urls):
            try:
                response = requests.get(url)
                response.raise_for_status()
                
                filename = f'sample_{i+1}.jpg'
                filepath = os.path.join(f'data/{category}', filename)
                
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                
                print(f"Downloaded {filename} to {category}")
                
            except Exception as e:
                print(f"Failed to download {url}: {e}")

def main():
    """Main function to setup dataset"""
    print("Aegis AI - Dataset Setup")
    print("=" * 40)
    
    # Create data directory
    os.makedirs('data', exist_ok=True)
    
    choice = input("""
Choose dataset option:
1. Download RDD2020 (large, real road damage data)
2. Create sample dataset (small, for demo)
3. Skip dataset setup

Enter choice (1-3): """).strip()
    
    if choice == '1':
        # Download RDD2020 dataset
        dataset_url = "https://mycityreport.s3-ap-northeast-1.amazonaws.com/02_RoadDamageDataset/RDD2020.tar.gz"
        dataset_file = "RDD2020.tar.gz"
        
        try:
            download_file(dataset_url, dataset_file)
            extract_archive(dataset_file, '.')
            organize_rdd2020_dataset('RDD2020')
            
            # Cleanup
            os.remove(dataset_file)
            shutil.rmtree('RDD2020', ignore_errors=True)
            
            print("\n✅ RDD2020 dataset organized successfully!")
            
        except Exception as e:
            print(f"\n❌ Failed to download RDD2020: {e}")
            print("Falling back to sample dataset...")
            create_sample_dataset()
    
    elif choice == '2':
        create_sample_dataset()
        print("\n✅ Sample dataset created successfully!")
    
    elif choice == '3':
        print("Skipping dataset setup. You'll need to add images manually to data/ folders.")
    
    else:
        print("Invalid choice. Creating sample dataset...")
        create_sample_dataset()
    
    print("\nNext steps:")
    print("1. Run: python train.py")
    print("2. Start backend: uvicorn app.main:app --reload")
    print("3. Test the complete flow!")

if __name__ == "__main__":
    main()

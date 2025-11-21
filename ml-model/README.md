# ML Model Training

This directory contains the machine learning model training scripts for Aegis AI.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Prepare your dataset:
```
data/
├── pothole/
│   ├── image1.jpg
│   ├── image2.jpg
│   └── ...
├── broken_streetlight/
│   ├── image1.jpg
│   ├── image2.jpg
│   └── ...
├── damaged_sidewalk/
│   ├── image1.jpg
│   ├── image2.jpg
│   └── ...
└── other/
    ├── image1.jpg
    ├── image2.jpg
    └── ...
```

## Training

Run the training script:
```bash
python train.py
```

The script will:
- Load images from the `data/` directory
- Split data into train/validation/test sets
- Train a CNN model for issue classification
- Save the trained model to `models/issue_classifier.pth`
- Generate training plots and evaluation metrics

## Model Architecture

The model uses a custom CNN with:
- 4 convolutional blocks with batch normalization
- Max pooling for downsampling
- Dropout for regularization
- Adaptive average pooling
- Fully connected layers for classification

## Output

After training, you'll find:
- `models/issue_classifier.pth` - Trained model weights
- `models/training_history.png` - Training/validation curves
- `models/confusion_matrix.png` - Confusion matrix
- `models/training_history.json` - Training metrics

## Integration

The trained model is integrated into the FastAPI backend via `app/services/ml_service.py`.


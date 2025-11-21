# Aegis AI - Quick Start for Demo

## Prerequisites
- Docker & Docker Compose
- Python 3.11+
- Node.js 18+
- React Native CLI (for mobile)

## 1. Environment Setup

```bash
# Clone and setup
cd aegis-ai

# Backend environment
cp backend/.env.example backend/.env
# Edit backend/.env with your settings

# Start database
docker-compose up -d postgres

# Install backend dependencies
cd backend
pip install -r requirements.txt

# Initialize database
python -c "from app.database import engine; from app.models.database_models import Base; Base.metadata.create_all(bind=engine)"
```

## 2. Train AI Model with Real Data

```bash
cd ml-model

# Download road damage dataset
# Option 1: RDD2020 Dataset (free)
wget https://mycityreport.s3-ap-northeast-1.amazonaws.com/02_RoadDamageDataset/RDD2020.tar.gz
tar -xzf RDD2020.tar.gz

# Option 2: Use sample data for demo
mkdir -p data/{pothole,broken_streetlight,damaged_sidewalk,other}
# Add sample images to each folder

# Train model
python train.py
```

## 3. Start Backend

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 4. Start Web Dashboard

```bash
cd web-dashboard
npm install
npm run dev
```

## 5. Mobile App Setup

```bash
cd mobile
npm install

# For Android
npx react-native run-android

# For iOS (Mac only)
npx react-native run-ios
```

## Demo Flow
1. **Mobile**: Take photo of pothole → Submit
2. **Backend**: AI classifies → Stores in database
3. **Dashboard**: Shows issue on map → City worker updates status
4. **Mobile**: User sees status update

## Troubleshooting
- Database connection issues: Check Docker is running
- Mobile app won't start: Check React Native setup
- AI model errors: Ensure dataset is in correct format


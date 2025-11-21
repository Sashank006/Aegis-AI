# Aegis AI - Chicago Demo Setup

## 🏙️ Chicago-Focused Implementation

This demo is specifically designed for Chicago infrastructure issues, using real Chicago data and coordinates.

## Quick Demo Setup (30 minutes)

### 1. Environment Setup
```bash
cd aegis-ai

# Copy environment file
cp backend/.env.example backend/.env

# Start database
docker-compose up -d postgres
```

### 2. Database Initialization
```bash
cd backend
pip install -r requirements.txt

# Initialize database with Chicago sample data
python init_db.py
```

### 3. AI Model Training (Chicago Data)
```bash
cd ml-model

# Download Chicago-specific datasets
python chicago_datasets.py

# Train model on Chicago infrastructure
python train.py
```

### 4. Start Backend
```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 5. Start Web Dashboard
```bash
cd web-dashboard
npm install
npm run dev
```

### 6. Mobile App (Optional for Demo)
```bash
cd mobile
npm install
npx react-native run-android  # or run-ios
```

## 🎯 Demo Flow for Grainger Scholarship

### **Demo Script (5 minutes)**

1. **Show Mobile App** (2 minutes)
   - Open app → Login as resident
   - Take photo of "pothole" (use sample image)
   - Submit with GPS location
   - Show "Issue submitted successfully"

2. **Show Web Dashboard** (2 minutes)
   - Login as city worker
   - Show map with Chicago issues
   - Click on issue → See photo and details
   - Update status: pending → verified → in progress → resolved

3. **Show AI Classification** (1 minute)
   - Explain how AI automatically classifies issues
   - Show confidence scores
   - Mention training on Chicago 311 data

### **Key Demo Points**
- ✅ **Real Chicago locations** (Michigan Ave, State St, etc.)
- ✅ **Chicago 311 data integration**
- ✅ **AI trained on road damage datasets**
- ✅ **Complete citizen → city worker workflow**
- ✅ **Mobile-first approach** (key differentiator)

## 📊 Chicago-Specific Features

### **Real Chicago Data**
- Chicago 311 API integration
- Real Chicago street coordinates
- Chicago-style infrastructure issues (potholes, streetlights, sidewalks)

### **Chicago Infrastructure Focus**
- **Potholes**: Chicago's biggest problem (winter freeze-thaw)
- **Streetlights**: Aging infrastructure in the Loop
- **Sidewalks**: Tree root damage, weather wear
- **Other**: Street flooding, drainage issues

### **Sample Data Locations**
- Michigan Avenue (near Chicago River)
- State Street (in the Loop)
- Wacker Drive (downtown)
- Lake Shore Drive (after winter damage)
- Rush Street (nightlife district)

## 🎥 Recording Tips for Scholarship

### **Screen Recording Setup**
1. **Mobile**: Use screen recorder on phone/emulator
2. **Web**: Use OBS or built-in screen recorder
3. **Split screen**: Show mobile + dashboard simultaneously

### **Narration Script**
> "Aegis AI transforms how Chicago residents report infrastructure issues. Instead of calling 311 or filling out forms, residents simply take a photo with their phone. Our AI automatically classifies the issue type and location, then routes it to the appropriate city department. City workers can see all issues on a real-time map, prioritize repairs, and update residents on progress."

### **Key Metrics to Highlight**
- **Speed**: 30-second reporting vs 10-minute phone call
- **Accuracy**: GPS coordinates vs "near the blue building"
- **Efficiency**: AI classification vs manual sorting
- **Transparency**: Real-time status updates

## 🚀 Production Deployment (Post-Scholarship)

### **Chicago City Integration**
- Integrate with Chicago 311 system
- Connect to CDOT (Chicago Department of Transportation)
- Partner with Chicago Data Portal
- Deploy to Chicago.gov

### **Scale for Chicago**
- **Population**: 2.7M residents
- **Expected users**: 50,000-100,000 active users
- **Monthly reports**: 10,000-20,000 issues
- **Storage needed**: 50-100GB (Cloudinary Pro: $89/month)

## 📱 Demo Credentials

### **Mobile App**
- Email: `resident@example.com`
- Password: `resident123`

### **Web Dashboard**
- Email: `worker@cityofchicago.org`
- Password: `worker123`

### **Admin Access**
- Email: `admin@aegis-ai.com`
- Password: `admin123`

## 🎯 Success Metrics for Demo

- ✅ Mobile app captures and submits issues
- ✅ AI classifies issues with >70% accuracy
- ✅ Dashboard shows real-time Chicago map
- ✅ Complete workflow: photo → AI → dashboard (< 5 seconds)
- ✅ Professional UI/UX suitable for city deployment

This Chicago-focused implementation shows real-world applicability and demonstrates understanding of urban infrastructure challenges specific to Chicago.


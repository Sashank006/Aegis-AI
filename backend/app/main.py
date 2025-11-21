from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
import os

from app.database import engine
from app.models import database_models
# MODIFIED: Re-enabled all routers
from app.api import auth, issues, gamification, notifications
from app.core.config import settings

# Create database tables
database_models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Aegis AI API",
    description="Smart City Infrastructure Monitoring API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    # A simple wildcard is fine for local demo purposes
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all routers
app.include_router(auth.router, prefix="/auth", tags=["authentication"])
app.include_router(issues.router, prefix="/issues", tags=["issues"])
app.include_router(gamification.router, prefix="/gamification", tags=["gamification"])
app.include_router(notifications.router, prefix="/notifications", tags=["notifications"])


# Mount static files for image serving if the directory exists
if hasattr(settings, 'UPLOAD_DIR') and os.path.exists(settings.UPLOAD_DIR):
    app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

@app.get("/")
async def root():
    return {"message": "Aegis AI API - Smart City Infrastructure Monitoring"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "aegis-ai-api"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
#!/usr/bin/env python3
"""
Initialize database with tables and sample data
"""

import os
import sys
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models.database_models import User, Issue, Location
from app.models.gamification_models import (
    UserProfile, Badge, UserBadge, ProjectBundle, ProjectPetition,
    WorkerProfile, WorkerResponse, WorkCompletion, NotificationSubscription
)
from app.core.config import settings
import hashlib

def get_password_hash(password: str) -> str:
    # Simple hash for demo purposes
    return hashlib.sha256(password.encode()).hexdigest()

def create_gamification_data(db):
    """Create sample gamification data"""
    import json
    
    # Create badges
    badges_data = [
        {"name": "Pothole Pioneer", "description": "First pothole report", "icon": "🕳️", "points_required": 0},
        {"name": "Graffiti Guardian", "description": "Reported graffiti", "icon": "🎨", "points_required": 0},
        {"name": "Streetlight Sentinel", "description": "Reported broken streetlight", "icon": "💡", "points_required": 0},
        {"name": "Sidewalk Scout", "description": "Reported sidewalk damage", "icon": "🚶", "points_required": 0},
        {"name": "Community Champion", "description": "10 verified reports", "icon": "🏆", "points_required": 100},
        {"name": "Neighborhood Hero", "description": "50 verified reports", "icon": "🦸", "points_required": 500},
    ]
    
    for badge_data in badges_data:
        badge = Badge(**badge_data)
        db.add(badge)
    
    # Create user profiles
    users = db.query(User).all()
    for user in users:
        profile = UserProfile(
            user_id=user.id,
            reputation_score=50 if user.role.value == "city_worker" else 25,
            total_points=100 if user.role.value == "city_worker" else 50,
            reports_submitted=5 if user.role.value == "resident" else 0,
            reports_resolved=3 if user.role.value == "resident" else 0
        )
        db.add(profile)
    
    # Create worker profiles
    worker_users = [u for u in users if u.role.value == "city_worker"]
    for worker in worker_users:
        worker_profile = WorkerProfile(
            user_id=worker.id,
            company_name="Chicago Department of Transportation" if "worker" in worker.email else "City of Chicago",
            expertise_areas=json.dumps(["pothole_repair", "pavement_maintenance", "streetlight_repair"]),
            bio="Experienced city worker dedicated to maintaining Chicago's infrastructure",
            rating=4.5,
            total_responses=10
        )
        db.add(worker_profile)
    
    # Create project bundles
    bundle = ProjectBundle(
        name="Michigan Avenue Infrastructure Project",
        description="Comprehensive repair of potholes and streetlights on Michigan Avenue",
        status="pending",
        priority_score=15,
        total_votes=8
    )
    db.add(bundle)
    db.commit()
    db.refresh(bundle)
    
    # Link some issues to the bundle
    issues = db.query(Issue).limit(3).all()
    for issue in issues:
        issue.project_bundle_id = bundle.id
        issue.tags = json.dumps(["pothole", "pavement", "michigan-ave"])
        db.add(issue)
    
    db.commit()
    print("✅ Created gamification data (badges, profiles, project bundles)")

def init_database():
    """Initialize database with tables and sample data"""
    print("Initializing Aegis AI database...")
    
    try:
        # Create engine
        engine = create_engine(settings.DATABASE_URL)
        
        # Create all tables
        print("Creating database tables...")
        Base.metadata.create_all(bind=engine)
        
        # Create session
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        db = SessionLocal()
        
        # Skip PostGIS extension for SQLite demo
        print("Using SQLite database (PostGIS not needed for demo)")
        
        # Create sample users
        print("Creating sample users...")
        
        # Check if users already exist
        existing_users = db.query(User).count()
        if existing_users == 0:
            # Create admin user
            admin_user = User(
                email="admin@aegis-ai.com",
                password_hash=get_password_hash("admin"),
                role="city_worker"
            )
            db.add(admin_user)
            
            # Create resident user
            resident_user = User(
                email="resident@example.com", 
                password_hash=get_password_hash("resident"),
                role="resident"
            )
            db.add(resident_user)
            
            # Create Chicago city worker
            worker_user = User(
                email="worker@cityofchicago.org",
                password_hash=get_password_hash("worker"),
                role="city_worker"
            )
            db.add(worker_user)
            
            db.commit()
            print("✅ Sample users created:")
            print("   - admin@aegis-ai.com / admin123 (city_worker)")
            print("   - resident@example.com / resident123 (resident)")
            print("   - worker@cityofchicago.org / worker123 (city_worker)")
        else:
            print(f"✅ {existing_users} users already exist")
        
        # Create sample issues (if none exist)
        existing_issues = db.query(Issue).count()
        if existing_issues == 0:
            print("Creating sample issues...")
            
            # Get the resident user
            resident = db.query(User).filter(User.email == "resident@example.com").first()
            
            if resident:
                sample_issues = [
                    {
                        "issue_type": "pothole",
                        "description": "Large pothole on Michigan Avenue near the Chicago River",
                        "latitude": 41.8781,
                        "longitude": -87.6298,
                        "status": "pending",
                        "confidence_score": 0.85
                    },
                    {
                        "issue_type": "broken_streetlight", 
                        "description": "Streetlight out on State Street in the Loop",
                        "latitude": 41.8781,
                        "longitude": -87.6278,
                        "status": "verified",
                        "confidence_score": 0.92
                    },
                    {
                        "issue_type": "damaged_sidewalk",
                        "description": "Cracked sidewalk on Wacker Drive causing tripping hazard",
                        "latitude": 41.8781,
                        "longitude": -87.6364,
                        "status": "in_progress",
                        "confidence_score": 0.78
                    },
                    {
                        "issue_type": "pothole",
                        "description": "Multiple potholes on Lake Shore Drive after winter",
                        "latitude": 41.8781,
                        "longitude": -87.6148,
                        "status": "resolved",
                        "confidence_score": 0.88
                    },
                    {
                        "issue_type": "broken_streetlight",
                        "description": "Streetlight flickering on Rush Street",
                        "latitude": 41.8986,
                        "longitude": -87.6256,
                        "status": "pending",
                        "confidence_score": 0.75
                    }
                ]
                
                for issue_data in sample_issues:
                    issue = Issue(
                        user_id=resident.id,
                        **issue_data
                    )
                    db.add(issue)
                
                db.commit()
                print(f"✅ Created {len(sample_issues)} sample issues")
            else:
                print("⚠️  No resident user found, skipping sample issues")
        else:
            print(f"✅ {existing_issues} issues already exist")
        
        # Create gamification data
        print("Creating gamification data...")
        create_gamification_data(db)
        
        db.close()
        print("\n🎉 Database initialization complete!")
        print("\nYou can now:")
        print("1. Start the backend: uvicorn app.main:app --reload")
        print("2. Visit http://localhost:8000/docs for API documentation")
        print("3. Login with the sample users above")
        
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        sys.exit(1)

def reset_database():
    """Reset database (drop and recreate all tables)"""
    print("⚠️  WARNING: This will delete all data!")
    confirm = input("Are you sure? Type 'yes' to continue: ")
    
    if confirm.lower() != 'yes':
        print("Cancelled.")
        return
    
    try:
        engine = create_engine(settings.DATABASE_URL)
        print("Dropping all tables...")
        Base.metadata.drop_all(bind=engine)
        print("Recreating tables...")
        Base.metadata.create_all(bind=engine)
        print("✅ Database reset complete!")
        
        # Reinitialize with sample data
        init_database()
        
    except Exception as e:
        print(f"❌ Database reset failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "reset":
        reset_database()
    else:
        init_database()

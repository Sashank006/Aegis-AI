import sys
import os
import random # Added for variety

# This allows the script to find your 'app' module
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '.')))

from sqlalchemy.orm import sessionmaker
from passlib.context import CryptContext
from app.database import engine
from app.models.database_models import (
    Base, User, Issue, ProjectBundle, UserProfile, WorkerProfile,
    NotificationSubscription, IssueVote, WorkerResponse, WorkCompletion,
    UserRole, IssueStatus, IssueType # Added Enums
)

# Create a new session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
db = SessionLocal()

# Use the same password context as the application
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password):
    return pwd_context.hash(password)

def setup_database():
    print("-> Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Tables created successfully.")

    # --- ADD WORKER USER ---
    print("\n-> Adding/Updating the 'worker' user...")
    worker_email = "worker@cityofchicago.org"
    worker_user = db.query(User).filter(User.email == worker_email).first()
    if not worker_user:
        hashed_password = get_password_hash("worker")
        worker_user = User(
            email=worker_email,
            password_hash=hashed_password,
            role=UserRole.CITY_WORKER # Use Enum
        )
        db.add(worker_user)
        db.commit()
        db.refresh(worker_user)
        print("✅ User 'worker@cityofchicago.org' created.")
    else:
        print("   User 'worker' already exists.")

    # --- ADD RESIDENT USER ---
    print("\n-> Adding/Updating the 'resident' user...")
    resident_email = "resident@example.com"
    resident_user = db.query(User).filter(User.email == resident_email).first()
    if not resident_user:
        hashed_password = get_password_hash("resident")
        resident_user = User(
            email=resident_email,
            password_hash=hashed_password,
            role=UserRole.RESIDENT # Use Enum
        )
        db.add(resident_user)
        db.commit()
        db.refresh(resident_user)
        print("✅ User 'resident@example.com' created.")
    else:
        print("   User 'resident' already exists.")


    # --- ADD SAMPLE ISSUES ---
    print("\n-> Adding sample issues...")
    issues_to_add = [
        {
            "user_id": resident_user.id, # Reported by resident
            "issue_type": IssueType.POTHOLE,
            "description": "Large pothole on Michigan Ave near Tribune Tower",
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/3/3d/Pothole_on_60th_Street_in_Uptown_Chicago.jpg",
            "latitude": 41.8903,
            "longitude": -87.6238,
            "status": IssueStatus.PENDING
        },
        {
            "user_id": resident_user.id, # Reported by resident
            "issue_type": IssueType.BROKEN_STREETLIGHT,
            "description": "Streetlight out at corner of State and Lake",
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a2/Broken_Street_Light.jpg/800px-Broken_Street_Light.jpg",
            "latitude": 41.8858,
            "longitude": -87.6278,
            "status": IssueStatus.VERIFIED # Example of a verified issue
        },
        {
            "user_id": worker_user.id, # Reported by worker (example)
            "issue_type": IssueType.DAMAGED_SIDEWALK,
            "description": "Cracked sidewalk section on Adams St bridge",
            "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5e/Sidewalk_crack_and_displacement.jpg/1024px-Sidewalk_crack_and_displacement.jpg",
            "latitude": 41.8795,
            "longitude": -87.6270,
            "status": IssueStatus.IN_PROGRESS # Example of in-progress issue
        }
    ]

    added_count = 0
    for issue_data in issues_to_add:
        issue_exists = db.query(Issue).filter(Issue.description == issue_data["description"]).first()
        if not issue_exists:
            new_issue = Issue(**issue_data) # Use dictionary unpacking
            db.add(new_issue)
            added_count += 1
        else:
             print(f'   Skipping existing issue: {issue_data["description"]}')

    if added_count > 0:
        db.commit()
        print(f"✅ Added {added_count} new sample issues.")
    else:
        print("   All sample issues already exist.")


if __name__ == "__main__":
    # Delete the old DB to ensure a clean start
    db_file = "aegis_ai.db"
    if os.path.exists(db_file):
        try:
            db.close() # Close connection before deleting
            os.remove(db_file)
            print(f"-> Deleted old database file: {db_file}")
        except Exception as e:
            print(f"Error deleting database file: {e}. Please close any programs using it (like DB Browser) and try again.")
            sys.exit(1) # Exit if we can't delete the file
    
    # Re-establish DB connection for setup
    db = SessionLocal()
    setup_database()
    db.close()
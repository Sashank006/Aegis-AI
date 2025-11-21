from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.database_models import User, Issue
from app.models.database_models import (
    UserProfile, Badge, UserBadge, IssueVote, ProjectBundle, 
    ProjectPetition, WorkerProfile, WorkerResponse, WorkCompletion
)
from app.api.auth import get_current_user
from app.core.config import settings
import json

router = APIRouter()

# Recommendation 1: Civic Steward Gamification System

@router.get("/profile/{user_id}")
async def get_user_profile(user_id: int, db: Session = Depends(get_db)):
    """Get user profile with gamification data"""
    profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
    if not profile:
        # Create profile if it doesn't exist
        profile = UserProfile(user_id=user_id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    
    return {
        "user_id": profile.user_id,
        "reputation_score": profile.reputation_score,
        "total_points": profile.total_points,
        "reports_submitted": profile.reports_submitted,
        "reports_resolved": profile.reports_resolved,
        "reports_verified": profile.reports_verified,
        "badges": [{"name": ub.badge.name, "icon": ub.badge.icon, "earned_at": ub.earned_at} 
                  for ub in profile.badges]
    }

@router.post("/vote/{issue_id}")
async def vote_on_issue(
    issue_id: int,
    vote_type: str,  # 'verify', 'priority', 'duplicate'
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Vote on an issue for verification or priority"""
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")
    
    # Get or create user profile
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if not profile:
        profile = UserProfile(user_id=current_user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    
    # Check if user already voted
    existing_vote = db.query(IssueVote).filter(
        IssueVote.issue_id == issue_id,
        IssueVote.voter_id == profile.id,
        IssueVote.vote_type == vote_type
    ).first()
    
    if existing_vote:
        raise HTTPException(status_code=400, detail="Already voted on this issue")
    
    # Create vote
    vote = IssueVote(
        issue_id=issue_id,
        voter_id=profile.id,
        vote_type=vote_type
    )
    db.add(vote)
    
    # Update issue vote counts
    if vote_type == "verify":
        issue.verification_votes += 1
    elif vote_type == "priority":
        issue.priority_votes += 1
    
    # Award points to voter
    profile.total_points += 5
    profile.reputation_score += 2
    
    db.commit()
    
    return {"message": f"Vote recorded for {vote_type}", "points_awarded": 5}

@router.get("/badges")
async def get_available_badges(db: Session = Depends(get_db)):
    """Get all available badges"""
    badges = db.query(Badge).all()
    return [{
        "id": badge.id,
        "name": badge.name,
        "description": badge.description,
        "icon": badge.icon,
        "points_required": badge.points_required
    } for badge in badges]

@router.get("/leaderboard")
async def get_leaderboard(
    limit: int = 10,
    neighborhood: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get neighborhood leaderboard"""
    query = db.query(UserProfile).join(User).order_by(UserProfile.reputation_score.desc())
    
    if neighborhood:
        # Filter by neighborhood (would need location data)
        pass
    
    profiles = query.limit(limit).all()
    
    return [{
        "user_id": profile.user_id,
        "reputation_score": profile.reputation_score,
        "total_points": profile.total_points,
        "reports_submitted": profile.reports_submitted,
        "badge_count": len(profile.badges)
    } for profile in profiles]

# Recommendation 2: Collaborative Issue Bundling

@router.post("/bundle/issues")
async def create_project_bundle(
    issue_ids: List[int],
    name: str,
    description: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a project bundle from related issues"""
    # Verify all issues exist
    issues = db.query(Issue).filter(Issue.id.in_(issue_ids)).all()
    if len(issues) != len(issue_ids):
        raise HTTPException(status_code=400, detail="Some issues not found")
    
    # Create project bundle
    bundle = ProjectBundle(
        name=name,
        description=description,
        priority_score=sum(issue.priority_votes for issue in issues)
    )
    db.add(bundle)
    db.commit()
    db.refresh(bundle)
    
    # Link issues to bundle
    for issue in issues:
        issue.project_bundle_id = bundle.id
        db.add(issue)
    
    db.commit()
    
    return {
        "bundle_id": bundle.id,
        "name": bundle.name,
        "issue_count": len(issues),
        "priority_score": bundle.priority_score
    }

@router.post("/bundle/{bundle_id}/petition")
async def sign_project_petition(
    bundle_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Sign a petition for a project bundle"""
    bundle = db.query(ProjectBundle).filter(ProjectBundle.id == bundle_id).first()
    if not bundle:
        raise HTTPException(status_code=404, detail="Project bundle not found")
    
    # Check if already signed
    existing_petition = db.query(ProjectPetition).filter(
        ProjectPetition.project_bundle_id == bundle_id,
        ProjectPetition.user_id == current_user.id
    ).first()
    
    if existing_petition:
        raise HTTPException(status_code=400, detail="Already signed this petition")
    
    # Create petition
    petition = ProjectPetition(
        project_bundle_id=bundle_id,
        user_id=current_user.id
    )
    db.add(petition)
    
    # Update bundle vote count
    bundle.total_votes += 1
    
    db.commit()
    
    return {"message": "Petition signed successfully", "total_votes": bundle.total_votes}

@router.get("/bundles")
async def get_project_bundles(
    status: Optional[str] = None,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get project bundles with filtering"""
    query = db.query(ProjectBundle)
    
    if status:
        query = query.filter(ProjectBundle.status == status)
    
    bundles = query.order_by(ProjectBundle.priority_score.desc()).limit(limit).all()
    
    return [{
        "id": bundle.id,
        "name": bundle.name,
        "description": bundle.description,
        "status": bundle.status,
        "priority_score": bundle.priority_score,
        "total_votes": bundle.total_votes,
        "issue_count": len(bundle.issues),
        "created_at": bundle.created_at
    } for bundle in bundles]

# Recommendation 3: Worker Profiles and Expertise

@router.post("/worker/profile")
async def create_worker_profile(
    company_name: str,
    expertise_areas: List[str],
    bio: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create or update worker profile"""
    if current_user.role.value != "city_worker":
        raise HTTPException(status_code=403, detail="Only city workers can create profiles")
    
    profile = db.query(WorkerProfile).filter(WorkerProfile.user_id == current_user.id).first()
    
    if profile:
        # Update existing profile
        profile.company_name = company_name
        profile.expertise_areas = json.dumps(expertise_areas)
        profile.bio = bio
    else:
        # Create new profile
        profile = WorkerProfile(
            user_id=current_user.id,
            company_name=company_name,
            expertise_areas=json.dumps(expertise_areas),
            bio=bio
        )
        db.add(profile)
    
    db.commit()
    db.refresh(profile)
    
    return {
        "id": profile.id,
        "company_name": profile.company_name,
        "expertise_areas": expertise_areas,
        "bio": profile.bio,
        "rating": float(profile.rating)
    }

@router.post("/issue/{issue_id}/response")
async def respond_to_issue(
    issue_id: int,
    response_text: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Worker responds to an issue question"""
    if current_user.role.value != "city_worker":
        raise HTTPException(status_code=403, detail="Only city workers can respond")
    
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")
    
    worker_profile = db.query(WorkerProfile).filter(WorkerProfile.user_id == current_user.id).first()
    if not worker_profile:
        raise HTTPException(status_code=400, detail="Worker profile not found")
    
    response = WorkerResponse(
        issue_id=issue_id,
        worker_id=worker_profile.id,
        response_text=response_text
    )
    db.add(response)
    
    # Update worker stats
    worker_profile.total_responses += 1
    
    db.commit()
    
    return {"message": "Response posted successfully", "response_id": response.id}

# Recommendation 4: Work Completion with Proof

@router.post("/issue/{issue_id}/complete")
async def complete_work(
    issue_id: int,
    completion_notes: str,
    completion_photo_url: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Mark work as completed with verifiable proof"""
    if current_user.role.value != "city_worker":
        raise HTTPException(status_code=403, detail="Only city workers can complete work")
    
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")
    
    # Create work completion record
    completion = WorkCompletion(
        issue_id=issue_id,
        worker_id=current_user.id,
        completion_photo_url=completion_photo_url,
        completion_notes=completion_notes
    )
    db.add(completion)
    
    # Update issue status
    issue.status = "resolved"
    
    # Award points to original reporter
    reporter_profile = db.query(UserProfile).filter(UserProfile.user_id == issue.user_id).first()
    if reporter_profile:
        reporter_profile.reports_resolved += 1
        reporter_profile.total_points += 20
        reporter_profile.reputation_score += 10
        db.add(reporter_profile)
    
    db.commit()
    
    return {
        "message": "Work completed successfully",
        "completion_id": completion.id,
        "points_awarded": 20
    }

@router.get("/issue/{issue_id}/completion")
async def get_work_completion(
    issue_id: int,
    db: Session = Depends(get_db)
):
    """Get work completion proof for an issue"""
    completion = db.query(WorkCompletion).filter(WorkCompletion.issue_id == issue_id).first()
    if not completion:
        raise HTTPException(status_code=404, detail="No completion record found")
    
    return {
        "completion_id": completion.id,
        "completion_photo_url": completion.completion_photo_url,
        "completion_notes": completion.completion_notes,
        "completed_at": completion.completed_at,
        "verified": completion.verified,
        "worker_name": completion.worker.email
    }


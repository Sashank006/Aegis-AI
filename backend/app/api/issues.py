from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
# from sqlalchemy import func  # Commented out for SQLite demo
from typing import List, Optional
from decimal import Decimal
from fastapi import UploadFile, File, Form
from app.database import get_db
from app.models.database_models import User, Issue, IssueStatus, IssueType
from app.models.schemas import IssueCreate, IssueResponse, IssueUpdate
from app.api.auth import get_current_user
from app.core.config import settings
from app.services.ml_service import classify_issue
from app.services.storage_service import storage_service

router = APIRouter()


@router.post("/", response_model=IssueResponse)
async def create_issue(
    issue_type: IssueType = Form(...),
    description: Optional[str] = Form(None),
    latitude: Decimal = Form(...),
    longitude: Decimal = Form(...),
    image: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new issue with image upload and AI classification"""
    
    #Validate image file
    if not image.content_type.startswith('image/'):
        raise HTTPException(
            status_code=400,
            detail="File must be an image"
        )
    
    # Upload image using storage service
    image_url = storage_service.upload_image(image)
    
    # Classify issue using AI (for MVP, use user-provided type)
    predicted_type = issue_type
    confidence_score = 0.8  # Mock confidence for MVP
    
    # Create issue in database
    db_issue = Issue(
        user_id=current_user.id,
        issue_type=predicted_type,
        description=description,
        image_url=image_url,
        latitude=latitude,
        longitude=longitude,
        location=func.ST_SetSRID(func.ST_MakePoint(longitude, latitude), 4326),  # Commented out for SQLite demo
        confidence_score=confidence_score,
        status=IssueStatus.PENDING
    )
    
    db.add(db_issue)
    db.commit()
    db.refresh(db_issue)
    
    return db_issue

@router.get("/", response_model=List[IssueResponse])
async def get_issues(
    skip: int = 0,
    limit: int = 100,
    status: Optional[IssueStatus] = None,
    issue_type: Optional[IssueType] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get list of issues with optional filtering"""
    
    query = db.query(Issue)
    
    # Apply filters
    if status:
        query = query.filter(Issue.status == status)
    if issue_type:
        query = query.filter(Issue.issue_type == issue_type)
    
    # For residents, only show their own issues
    if current_user.role.value == "resident":
        query = query.filter(Issue.user_id == current_user.id)
    
    issues = query.offset(skip).limit(limit).all()
    return issues

@router.get("/{issue_id}", response_model=IssueResponse)
async def get_issue(
    issue_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific issue by ID"""
    
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        raise HTTPException(
            status_code=404,
            detail="Issue not found"
        )
    
    # For residents, only allow access to their own issues
    if current_user.role.value == "resident" and issue.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Not authorized to view this issue"
        )
    
    return issue

@router.patch("/{issue_id}", response_model=IssueResponse)
async def update_issue(
    issue_id: int,
    issue_update: IssueUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update an issue (only city workers can update status)"""
    
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        raise HTTPException(
            status_code=404,
            detail="Issue not found"
        )
    
    # Only city workers can update status
    if issue_update.status and current_user.role.value != "city_worker":
        raise HTTPException(
            status_code=403,
            detail="Only city workers can update issue status"
        )
    
    # Only the issue creator can update description
    if issue_update.description and issue.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Only the issue creator can update description"
        )
    
    # Update fields
    if issue_update.status:
        issue.status = issue_update.status
    if issue_update.description:
        issue.description = issue_update.description
    
    db.commit()
    db.refresh(issue)
    
    return issue

@router.post("/{issue_id}/verify")
async def verify_issue(
    issue_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Re-verify an issue using AI classification"""
    
    # Only city workers can trigger re-verification
    if current_user.role.value != "city_worker":
        raise HTTPException(
            status_code=403,
            detail="Only city workers can trigger verification"
        )
    
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        raise HTTPException(
            status_code=404,
            detail="Issue not found"
        )
    
    #if not issue.image_url:
        raise HTTPException(
            status_code=400,
            detail="Issue has no image to verify"
        )
    
    try:
        # Re-classify the issue
        classification_result = await classify_issue(issue.image_url)
        predicted_type = classification_result.get('predicted_type', issue.issue_type)
        confidence_score = classification_result.get('confidence', 0.0)
        
        # Update issue with new classification
        issue.issue_type = predicted_type
        issue.confidence_score = confidence_score
        issue.status = IssueStatus.VERIFIED
        
        db.commit()
        db.refresh(issue)
        
        return {
            "message": "Issue re-verified successfully",
            "predicted_type": predicted_type,
            "confidence_score": confidence_score
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to verify issue: {str(e)}"
        )

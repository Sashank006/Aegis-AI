from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from app.database import get_db
from app.models.database_models import User, Issue
from app.models.database_models import NotificationSubscription
from app.api.auth import get_current_user
from app.core.config import settings
import json
import requests
from datetime import datetime, timedelta

router = APIRouter()

# Recommendation 4: Proactive Alert System

@router.post("/subscribe")
async def subscribe_to_notifications(
    subscription_type: str,  # 'area', 'issue_type', 'project'
    subscription_data: Dict[str, Any],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Subscribe to proactive notifications"""
    
    # Validate subscription data based on type
    if subscription_type == "area":
        required_fields = ["latitude", "longitude", "radius"]
        if not all(field in subscription_data for field in required_fields):
            raise HTTPException(status_code=400, detail="Area subscription requires latitude, longitude, and radius")
    
    elif subscription_type == "issue_type":
        if "issue_types" not in subscription_data:
            raise HTTPException(status_code=400, detail="Issue type subscription requires issue_types list")
    
    elif subscription_type == "project":
        if "project_bundle_id" not in subscription_data:
            raise HTTPException(status_code=400, detail="Project subscription requires project_bundle_id")
    
    # Create subscription
    subscription = NotificationSubscription(
        user_id=current_user.id,
        subscription_type=subscription_type,
        subscription_data=json.dumps(subscription_data),
        is_active=True
    )
    db.add(subscription)
    db.commit()
    db.refresh(subscription)
    
    return {
        "subscription_id": subscription.id,
        "type": subscription_type,
        "data": subscription_data,
        "created_at": subscription.created_at
    }

@router.get("/subscriptions")
async def get_user_subscriptions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's notification subscriptions"""
    subscriptions = db.query(NotificationSubscription).filter(
        NotificationSubscription.user_id == current_user.id,
        NotificationSubscription.is_active == True
    ).all()
    
    return [{
        "id": sub.id,
        "type": sub.subscription_type,
        "data": json.loads(sub.subscription_data),
        "created_at": sub.created_at
    } for sub in subscriptions]

@router.delete("/subscription/{subscription_id}")
async def unsubscribe(
    subscription_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Unsubscribe from notifications"""
    subscription = db.query(NotificationSubscription).filter(
        NotificationSubscription.id == subscription_id,
        NotificationSubscription.user_id == current_user.id
    ).first()
    
    if not subscription:
        raise HTTPException(status_code=404, detail="Subscription not found")
    
    subscription.is_active = False
    db.commit()
    
    return {"message": "Unsubscribed successfully"}

@router.post("/send-scheduled-work-alert")
async def send_scheduled_work_alert(
    work_type: str,
    location: Dict[str, Any],
    scheduled_date: str,
    description: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Send proactive alerts about scheduled city work"""
    
    # Find users subscribed to this area
    area_subscriptions = db.query(NotificationSubscription).filter(
        NotificationSubscription.subscription_type == "area",
        NotificationSubscription.is_active == True
    ).all()
    
    affected_users = []
    for subscription in area_subscriptions:
        sub_data = json.loads(subscription.subscription_data)
        user_lat = sub_data.get("latitude")
        user_lng = sub_data.get("longitude")
        user_radius = sub_data.get("radius", 1000)  # meters
        
        work_lat = location.get("latitude")
        work_lng = location.get("longitude")
        
        # Simple distance calculation (in production, use proper geospatial queries)
        if user_lat and user_lng and work_lat and work_lng:
            distance = calculate_distance(user_lat, user_lng, work_lat, work_lng)
            if distance <= user_radius:
                affected_users.append(subscription.user_id)
    
    # Send notifications to affected users
    for user_id in affected_users:
        background_tasks.add_task(
            send_notification,
            user_id,
            "Scheduled Work Alert",
            f"{work_type} work scheduled for {scheduled_date} near your area. {description}"
        )
    
    return {
        "message": f"Alert sent to {len(affected_users)} users",
        "affected_users": len(affected_users)
    }

@router.get("/performance-dashboard")
async def get_performance_dashboard(
    ward: Optional[str] = None,
    time_period: str = "30d",  # 7d, 30d, 90d, 1y
    db: Session = Depends(get_db)
):
    """Get public performance dashboard data"""
    
    # Calculate time period
    if time_period == "7d":
        start_date = datetime.now() - timedelta(days=7)
    elif time_period == "30d":
        start_date = datetime.now() - timedelta(days=30)
    elif time_period == "90d":
        start_date = datetime.now() - timedelta(days=90)
    elif time_period == "1y":
        start_date = datetime.now() - timedelta(days=365)
    else:
        start_date = datetime.now() - timedelta(days=30)
    
    # Get issues in time period
    issues = db.query(Issue).filter(Issue.created_at >= start_date).all()
    
    # Calculate metrics
    total_issues = len(issues)
    resolved_issues = len([i for i in issues if i.status == "resolved"])
    pending_issues = len([i for i in issues if i.status == "pending"])
    in_progress_issues = len([i for i in issues if i.status == "in_progress"])
    
    # Calculate average resolution time
    resolved_with_times = [i for i in issues if i.status == "resolved" and i.updated_at]
    if resolved_with_times:
        avg_resolution_time = sum([
            (i.updated_at - i.created_at).total_seconds() / 3600  # hours
            for i in resolved_with_times
        ]) / len(resolved_with_times)
    else:
        avg_resolution_time = 0
    
    # Issues by type
    issue_types = {}
    for issue in issues:
        issue_type = issue.issue_type.value
        issue_types[issue_type] = issue_types.get(issue_type, 0) + 1
    
    # Issues by status
    status_counts = {}
    for issue in issues:
        status = issue.status.value
        status_counts[status] = status_counts.get(status, 0) + 1
    
    return {
        "time_period": time_period,
        "total_issues": total_issues,
        "resolved_issues": resolved_issues,
        "pending_issues": pending_issues,
        "in_progress_issues": in_progress_issues,
        "resolution_rate": (resolved_issues / total_issues * 100) if total_issues > 0 else 0,
        "average_resolution_time_hours": round(avg_resolution_time, 1),
        "issues_by_type": issue_types,
        "issues_by_status": status_counts,
        "last_updated": datetime.now().isoformat()
    }

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two points in meters (Haversine formula)"""
    import math
    
    R = 6371000  # Earth's radius in meters
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    a = (math.sin(delta_lat / 2) ** 2 + 
         math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    return R * c

async def send_notification(user_id: int, title: str, message: str):
    """Send notification to user (placeholder for actual notification service)"""
    # In production, this would integrate with:
    # - Push notification services (Firebase, APNs)
    # - Email services (SendGrid, AWS SES)
    # - SMS services (Twilio)
    # - In-app notifications
    
    print(f"Sending notification to user {user_id}: {title} - {message}")
    
    # For demo purposes, we'll just log the notification
    # In production, you'd implement actual notification delivery


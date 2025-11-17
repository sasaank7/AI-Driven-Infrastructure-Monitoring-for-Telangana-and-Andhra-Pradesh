"""
Pothole Detection API Endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
import shutil
import os

from ...database import get_db
from ...database.models import Pothole, User, Status, SeverityLevel
from ...ml_models.pothole_detector import PotholeDetector
from ...utils.geolocation import reverse_geocode, assign_zone_ward
from ...utils.notifications import send_alert_notification

router = APIRouter()

# Initialize ML model (singleton)
pothole_detector = PotholeDetector()

class PotholeResponse:
    """Pothole response schema"""
    pass

@router.post("/detect", response_model=dict)
async def detect_pothole(
    image: UploadFile = File(...),
    latitude: float = Form(...),
    longitude: float = Form(...),
    source: str = Form(default="mobile_app"),
    camera_id: Optional[str] = Form(default=None),
    db: Session = Depends(get_db)
):
    """
    Detect pothole from uploaded image

    Args:
        image: Image file containing potential pothole
        latitude: GPS latitude
        longitude: GPS longitude
        source: Detection source (mobile_app, cctv, dashcam, drone)
        camera_id: Camera identifier if from CCTV

    Returns:
        Detection results with pothole information
    """

    # Save uploaded image
    upload_dir = "uploads/potholes"
    os.makedirs(upload_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"pothole_{timestamp}_{image.filename}"
    file_path = os.path.join(upload_dir, filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(image.file, buffer)

    # Run ML detection
    detection_result = pothole_detector.detect(file_path)

    if not detection_result["detected"]:
        return {
            "detected": False,
            "message": "No pothole detected in the image",
            "confidence": detection_result.get("confidence", 0)
        }

    # Get location details
    address = reverse_geocode(latitude, longitude)
    zone, ward = assign_zone_ward(latitude, longitude)

    # Create pothole record
    pothole = Pothole(
        latitude=latitude,
        longitude=longitude,
        address=address,
        ward=ward,
        zone=zone,
        severity=SeverityLevel[detection_result["severity"].upper()],
        estimated_depth=detection_result.get("estimated_depth"),
        estimated_area=detection_result.get("estimated_area"),
        confidence_score=detection_result["confidence"],
        image_url=file_path,
        detection_image_url=detection_result.get("annotated_image_path"),
        detection_source=source,
        camera_id=camera_id,
        status=Status.PENDING,
        priority=calculate_priority(detection_result["severity"])
    )

    db.add(pothole)
    db.commit()
    db.refresh(pothole)

    # Send notifications to relevant officers
    await send_alert_notification(
        pothole_id=pothole.id,
        zone=zone,
        severity=pothole.severity.value
    )

    return {
        "detected": True,
        "pothole_id": pothole.id,
        "severity": pothole.severity.value,
        "estimated_depth": pothole.estimated_depth,
        "estimated_area": pothole.estimated_area,
        "confidence": pothole.confidence_score,
        "location": {
            "latitude": latitude,
            "longitude": longitude,
            "address": address,
            "ward": ward,
            "zone": zone
        },
        "status": pothole.status.value,
        "priority": pothole.priority
    }

@router.get("/list")
async def list_potholes(
    skip: int = 0,
    limit: int = 100,
    zone: Optional[str] = None,
    ward: Optional[str] = None,
    status: Optional[Status] = None,
    severity: Optional[SeverityLevel] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    """
    List potholes with filtering

    Args:
        skip: Number of records to skip (pagination)
        limit: Maximum number of records to return
        zone: Filter by GHMC zone
        ward: Filter by ward
        status: Filter by status
        severity: Filter by severity
        start_date: Filter by detection date (start)
        end_date: Filter by detection date (end)

    Returns:
        List of potholes matching criteria
    """

    query = db.query(Pothole)

    if zone:
        query = query.filter(Pothole.zone == zone)
    if ward:
        query = query.filter(Pothole.ward == ward)
    if status:
        query = query.filter(Pothole.status == status)
    if severity:
        query = query.filter(Pothole.severity == severity)
    if start_date:
        query = query.filter(Pothole.detected_at >= start_date)
    if end_date:
        query = query.filter(Pothole.detected_at <= end_date)

    total = query.count()
    potholes = query.order_by(Pothole.detected_at.desc()).offset(skip).limit(limit).all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": [serialize_pothole(p) for p in potholes]
    }

@router.get("/{pothole_id}")
async def get_pothole(pothole_id: int, db: Session = Depends(get_db)):
    """Get detailed information about a specific pothole"""

    pothole = db.query(Pothole).filter(Pothole.id == pothole_id).first()

    if not pothole:
        raise HTTPException(status_code=404, detail="Pothole not found")

    return serialize_pothole(pothole, detailed=True)

@router.put("/{pothole_id}/assign")
async def assign_pothole(
    pothole_id: int,
    officer_id: int,
    db: Session = Depends(get_db)
):
    """Assign pothole to a field officer"""

    pothole = db.query(Pothole).filter(Pothole.id == pothole_id).first()
    if not pothole:
        raise HTTPException(status_code=404, detail="Pothole not found")

    officer = db.query(User).filter(User.id == officer_id).first()
    if not officer:
        raise HTTPException(status_code=404, detail="Officer not found")

    pothole.assigned_to = officer_id
    pothole.assigned_at = datetime.utcnow()
    pothole.status = Status.IN_PROGRESS

    db.commit()

    return {
        "message": "Pothole assigned successfully",
        "pothole_id": pothole_id,
        "assigned_to": officer.full_name,
        "status": pothole.status.value
    }

@router.put("/{pothole_id}/resolve")
async def resolve_pothole(
    pothole_id: int,
    notes: str = Form(...),
    actual_cost: float = Form(...),
    resolution_image: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Mark pothole as resolved with resolution details"""

    pothole = db.query(Pothole).filter(Pothole.id == pothole_id).first()
    if not pothole:
        raise HTTPException(status_code=404, detail="Pothole not found")

    # Save resolution image
    upload_dir = "uploads/resolutions"
    os.makedirs(upload_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"resolution_{pothole_id}_{timestamp}_{resolution_image.filename}"
    file_path = os.path.join(upload_dir, filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(resolution_image.file, buffer)

    pothole.status = Status.COMPLETED
    pothole.resolved_at = datetime.utcnow()
    pothole.resolution_notes = notes
    pothole.actual_cost = actual_cost
    pothole.resolution_image_url = file_path

    db.commit()

    return {
        "message": "Pothole marked as resolved",
        "pothole_id": pothole_id,
        "resolved_at": pothole.resolved_at.isoformat(),
        "actual_cost": actual_cost
    }

@router.get("/analytics/summary")
async def get_pothole_analytics(
    zone: Optional[str] = None,
    days: int = 30,
    db: Session = Depends(get_db)
):
    """Get pothole analytics summary"""

    start_date = datetime.utcnow() - timedelta(days=days)

    query = db.query(Pothole).filter(Pothole.detected_at >= start_date)

    if zone:
        query = query.filter(Pothole.zone == zone)

    total_potholes = query.count()
    pending = query.filter(Pothole.status == Status.PENDING).count()
    in_progress = query.filter(Pothole.status == Status.IN_PROGRESS).count()
    resolved = query.filter(Pothole.status == Status.COMPLETED).count()

    severity_counts = {
        "minor": query.filter(Pothole.severity == SeverityLevel.MINOR).count(),
        "moderate": query.filter(Pothole.severity == SeverityLevel.MODERATE).count(),
        "severe": query.filter(Pothole.severity == SeverityLevel.SEVERE).count()
    }

    # Calculate average resolution time
    resolved_potholes = query.filter(Pothole.status == Status.COMPLETED).all()
    avg_resolution_time = 0
    if resolved_potholes:
        total_time = sum([
            (p.resolved_at - p.detected_at).total_seconds() / 3600
            for p in resolved_potholes if p.resolved_at
        ])
        avg_resolution_time = total_time / len(resolved_potholes)

    return {
        "period_days": days,
        "zone": zone,
        "total_potholes": total_potholes,
        "status_breakdown": {
            "pending": pending,
            "in_progress": in_progress,
            "resolved": resolved
        },
        "severity_breakdown": severity_counts,
        "avg_resolution_time_hours": round(avg_resolution_time, 2),
        "resolution_rate": round((resolved / total_potholes * 100), 2) if total_potholes > 0 else 0
    }

def calculate_priority(severity: str) -> int:
    """Calculate priority score based on severity"""
    priority_map = {
        "severe": 3,
        "moderate": 2,
        "minor": 1
    }
    return priority_map.get(severity.lower(), 1)

def serialize_pothole(pothole: Pothole, detailed: bool = False) -> dict:
    """Convert pothole object to dictionary"""

    base_data = {
        "id": pothole.id,
        "latitude": pothole.latitude,
        "longitude": pothole.longitude,
        "address": pothole.address,
        "ward": pothole.ward,
        "zone": pothole.zone,
        "severity": pothole.severity.value,
        "status": pothole.status.value,
        "confidence_score": pothole.confidence_score,
        "detected_at": pothole.detected_at.isoformat() if pothole.detected_at else None
    }

    if detailed:
        base_data.update({
            "estimated_depth": pothole.estimated_depth,
            "estimated_area": pothole.estimated_area,
            "image_url": pothole.image_url,
            "detection_image_url": pothole.detection_image_url,
            "detection_source": pothole.detection_source,
            "camera_id": pothole.camera_id,
            "priority": pothole.priority,
            "assigned_to": pothole.assigned_to,
            "assigned_at": pothole.assigned_at.isoformat() if pothole.assigned_at else None,
            "resolved_at": pothole.resolved_at.isoformat() if pothole.resolved_at else None,
            "resolution_notes": pothole.resolution_notes,
            "actual_cost": pothole.actual_cost,
            "resolution_image_url": pothole.resolution_image_url
        })

    return base_data

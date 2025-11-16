"""
Database Models for AI Infrastructure Monitoring System
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Enum, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

Base = declarative_base()

class SeverityLevel(enum.Enum):
    """Pothole severity classification"""
    MINOR = "minor"      # <2cm depth
    MODERATE = "moderate"  # 2-5cm depth
    SEVERE = "severe"    # >5cm depth

class Status(enum.Enum):
    """Issue status"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    REJECTED = "rejected"

class ViolationType(enum.Enum):
    """Construction violation types"""
    NO_PERMIT = "no_permit"
    FLOOR_EXTENSION = "floor_extension"
    LAND_ENCROACHMENT = "land_encroachment"
    ZONING_VIOLATION = "zoning_violation"
    ROAD_BLOCKAGE = "road_blockage"

class UserRole(enum.Enum):
    """User roles in the system"""
    ADMIN = "admin"
    ZONE_COMMISSIONER = "zone_commissioner"
    FIELD_OFFICER = "field_officer"
    ENGINEER = "engineer"
    CITIZEN = "citizen"

class User(Base):
    """User model for authentication and authorization"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    phone = Column(String)
    role = Column(Enum(UserRole), nullable=False)
    zone = Column(String)  # GHMC Zone or District
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    reported_potholes = relationship("Pothole", back_populates="reporter", foreign_keys="Pothole.reporter_id")
    assigned_potholes = relationship("Pothole", back_populates="assigned_officer", foreign_keys="Pothole.assigned_to")
    reported_constructions = relationship("IllegalConstruction", back_populates="reporter")

class Pothole(Base):
    """Pothole detection records"""
    __tablename__ = "potholes"

    id = Column(Integer, primary_key=True, index=True)

    # Location data
    latitude = Column(Float, nullable=False, index=True)
    longitude = Column(Float, nullable=False, index=True)
    address = Column(String)
    ward = Column(String, index=True)
    zone = Column(String, index=True)
    city = Column(String, default="Hyderabad")
    state = Column(String, default="Telangana")

    # Detection data
    severity = Column(Enum(SeverityLevel), nullable=False)
    estimated_depth = Column(Float)  # in cm
    estimated_area = Column(Float)  # in sq meters
    confidence_score = Column(Float)  # ML model confidence

    # Media
    image_url = Column(String)
    detection_image_url = Column(String)  # Image with bounding box
    video_frame_url = Column(String)

    # Detection source
    detection_source = Column(String)  # CCTV, Dashcam, Mobile App, Drone
    camera_id = Column(String)

    # Status tracking
    status = Column(Enum(Status), default=Status.PENDING)
    priority = Column(Integer, default=0)  # Higher number = higher priority

    # Assignment
    reporter_id = Column(Integer, ForeignKey("users.id"))
    assigned_to = Column(Integer, ForeignKey("users.id"))
    assigned_at = Column(DateTime)

    # Resolution
    resolved_at = Column(DateTime)
    resolution_notes = Column(Text)
    resolution_image_url = Column(String)
    estimated_cost = Column(Float)
    actual_cost = Column(Float)

    # Timestamps
    detected_at = Column(DateTime, default=datetime.utcnow, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    reporter = relationship("User", back_populates="reported_potholes", foreign_keys=[reporter_id])
    assigned_officer = relationship("User", back_populates="assigned_potholes", foreign_keys=[assigned_to])

class IllegalConstruction(Base):
    """Illegal construction detection records"""
    __tablename__ = "illegal_constructions"

    id = Column(Integer, primary_key=True, index=True)

    # Location data
    latitude = Column(Float, nullable=False, index=True)
    longitude = Column(Float, nullable=False, index=True)
    address = Column(String)
    survey_number = Column(String)
    ward = Column(String, index=True)
    zone = Column(String, index=True)
    city = Column(String)
    state = Column(String, default="Telangana")

    # Detection data
    violation_type = Column(Enum(ViolationType), nullable=False)
    building_footprint_area = Column(Float)  # sq meters
    estimated_height = Column(Float)  # meters
    estimated_floors = Column(Integer)
    approved_floors = Column(Integer)

    # Satellite imagery
    satellite_image_url = Column(String)
    segmentation_image_url = Column(String)
    historical_image_url = Column(String)
    detection_date = Column(DateTime)
    confidence_score = Column(Float)

    # Official records
    has_building_permit = Column(Boolean, default=False)
    permit_number = Column(String)
    owner_name = Column(String)
    owner_contact = Column(String)

    # Status tracking
    status = Column(Enum(Status), default=Status.PENDING)
    severity = Column(String)  # High, Medium, Low

    # Assignment
    reporter_id = Column(Integer, ForeignKey("users.id"))
    assigned_to = Column(Integer, ForeignKey("users.id"))
    assigned_at = Column(DateTime)

    # Resolution
    inspection_completed = Column(Boolean, default=False)
    inspection_date = Column(DateTime)
    inspection_notes = Column(Text)
    action_taken = Column(Text)  # Notice issued, Demolition, Fine, etc.
    fine_amount = Column(Float)
    resolved_at = Column(DateTime)

    # Metadata
    metadata = Column(JSON)  # Additional flexible data

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    reporter = relationship("User", back_populates="reported_constructions")

class Report(Base):
    """Analytics and reporting data"""
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    report_type = Column(String)  # daily, weekly, monthly, custom
    zone = Column(String)
    city = Column(String)

    # Pothole statistics
    total_potholes = Column(Integer, default=0)
    potholes_pending = Column(Integer, default=0)
    potholes_resolved = Column(Integer, default=0)
    avg_resolution_time = Column(Float)  # in hours

    # Construction statistics
    total_violations = Column(Integer, default=0)
    violations_pending = Column(Integer, default=0)
    violations_resolved = Column(Integer, default=0)

    # Financial
    total_estimated_cost = Column(Float)
    total_fines_collected = Column(Float)

    # Report metadata
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    generated_at = Column(DateTime, default=datetime.utcnow)
    generated_by = Column(Integer, ForeignKey("users.id"))

    report_data = Column(JSON)  # Detailed statistics

class ChatHistory(Base):
    """GenAI chatbot conversation history"""
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    phone_number = Column(String)  # For WhatsApp users

    user_message = Column(Text)
    bot_response = Column(Text)
    intent = Column(String)  # Complaint, Query, Status Check, etc.

    language = Column(String, default="en")  # en, te, ur

    created_at = Column(DateTime, default=datetime.utcnow)

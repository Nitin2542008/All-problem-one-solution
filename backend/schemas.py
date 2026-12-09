import datetime
from typing import List, Optional
from pydantic import BaseModel, Field

# AI Analysis
class AnalyzeProblemRequest(BaseModel):
    text: str = Field(..., min_length=3, description="Problem described by citizen in simple words")
    city: Optional[str] = Field("Delhi", description="City of the problem")
    address: Optional[str] = Field(None, description="Street or locality name")
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    language: Optional[str] = "en"

class AnalyzeProblemResponse(BaseModel):
    category: str
    category_display: str
    urgency: str
    confidence_score: float
    responsible_authority: str
    responsible_department: str
    jurisdiction_note: str
    sla_hours: int
    official_portal_url: Optional[str]
    structured_title: str
    structured_complaint: str
    key_points: List[str]
    recommended_actions: List[str]
    suggested_channels: List[dict]

# Timeline
class TimelineEventSchema(BaseModel):
    id: int
    status: str
    title: str
    description: str
    officer_name: Optional[str]
    created_at: datetime.datetime

    class Config:
        from_attributes = True

# Grievance
class GrievanceCreate(BaseModel):
    citizen_name: str = Field(..., min_length=2)
    citizen_phone: str = Field(..., min_length=10)
    citizen_email: Optional[str] = None
    
    original_text: str = Field(..., min_length=3)
    language: Optional[str] = "en"
    
    category: str
    urgency: str = "Medium"
    confidence_score: float = 0.95
    responsible_authority: str
    responsible_department: str
    submission_channel: str = "All Problem One Solution Direct"
    official_portal_url: Optional[str] = None
    
    structured_title: str
    structured_complaint: str
    
    city: str
    ward: Optional[str] = None
    pincode: Optional[str] = None
    address: str
    landmark: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    
    photo_url: Optional[str] = None

class GrievanceStatusUpdate(BaseModel):
    status: str
    assigned_officer: Optional[str] = None
    officer_contact: Optional[str] = None
    resolution_remarks: Optional[str] = None
    resolution_photo_url: Optional[str] = None
    status_note: Optional[str] = None

class GrievanceFeedbackCreate(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    notes: Optional[str] = None

class GrievanceReopenRequest(BaseModel):
    citizen_name: Optional[str] = None
    reason: str = Field(..., min_length=4, description="Reason for reopening grievance")

class DuplicateCheckRequest(BaseModel):
    category: Optional[str] = None
    city: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    keywords: Optional[str] = None

class DuplicateGrievanceItem(BaseModel):
    id: int
    reference_id: str
    structured_title: str
    category: str
    urgency: str
    status: str
    address: str
    upvotes_count: int
    distance_meters: Optional[float] = None
    photo_url: Optional[str] = None
    created_at: datetime.datetime

class DuplicateCheckResponse(BaseModel):
    has_potential_duplicates: bool
    count: int
    matches: List[DuplicateGrievanceItem] = []

class UpvoteRequest(BaseModel):
    citizen_identifier: str

class GrievanceSummary(BaseModel):
    id: int
    reference_id: str
    citizen_name: str
    category: str
    urgency: str
    structured_title: str
    city: str
    ward: Optional[str]
    address: str
    photo_url: Optional[str]
    status: str
    upvotes_count: int
    created_at: datetime.datetime
    sla_deadline: Optional[datetime.datetime]
    responsible_authority: str

    class Config:
        from_attributes = True

class GrievanceDetail(GrievanceSummary):
    citizen_phone: str
    citizen_email: Optional[str]
    original_text: str
    language: str
    confidence_score: float
    responsible_department: str
    submission_channel: str
    official_portal_url: Optional[str]
    structured_complaint: str
    landmark: Optional[str]
    pincode: Optional[str]
    latitude: Optional[float]
    longitude: Optional[float]
    assigned_officer: Optional[str]
    officer_contact: Optional[str]
    resolution_remarks: Optional[str]
    resolution_photo_url: Optional[str]
    citizen_feedback_rating: Optional[int]
    citizen_feedback_notes: Optional[str]
    updated_at: datetime.datetime
    timeline_events: List[TimelineEventSchema] = []

    class Config:
        from_attributes = True

# Department and City Schemas
class DepartmentSchema(BaseModel):
    id: int
    code: str
    name: str
    category: str
    jurisdiction: str
    description: Optional[str]
    nodal_officer_name: Optional[str]
    contact_phone: Optional[str]
    contact_email: Optional[str]
    official_portal_url: Optional[str]
    sla_hours: int

    class Config:
        from_attributes = True

class CitySchema(BaseModel):
    id: int
    name: str
    state: str
    default_lat: float
    default_lng: float
    municipal_body_name: str
    portal_url: Optional[str]
    helpline: Optional[str]
    departments: List[DepartmentSchema] = []

    class Config:
        from_attributes = True

# Stats / Analytics
class CivicStats(BaseModel):
    total_grievances: int
    resolved_grievances: int
    in_progress_grievances: int
    submitted_grievances: int
    reopened_grievances: int = 0
    overdue_grievances: int = 0
    resolution_rate: float
    avg_resolution_hours: float
    categories_breakdown: dict
    urgency_breakdown: dict
    city_breakdown: dict

class AnalyticsDeepDiveResponse(BaseModel):
    total_grievances: int
    resolved_grievances: int
    in_progress_grievances: int
    reopened_grievances: int
    overdue_grievances: int
    sla_compliance_rate: float
    resolution_rate: float
    avg_resolution_hours: float
    category_metrics: List[dict]
    city_leaderboard: List[dict]
    recent_activity: List[dict]

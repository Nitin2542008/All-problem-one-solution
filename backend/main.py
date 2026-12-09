import os
import random
import string
import datetime
import shutil
import csv
import io
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, Query, UploadFile, File, Form, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from pymongo.database import Database
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError
import math
import re

from .database import client, get_db, initialize_database, next_id
from .models import City, Department, Grievance, TimelineEvent, Upvote
from .schemas import (
    AnalyzeProblemRequest, AnalyzeProblemResponse,
    GrievanceCreate, GrievanceDetail, GrievanceSummary,
    GrievanceStatusUpdate, GrievanceFeedbackCreate, GrievanceReopenRequest,
    DuplicateCheckRequest, DuplicateGrievanceItem, DuplicateCheckResponse,
    UpvoteRequest, CitySchema, CivicStats, AnalyticsDeepDiveResponse
)
from .routing_engine import RoutingEngine
from .pdf_generator import generate_grievance_pdf
from .seed_data import seed_initial_data

@asynccontextmanager
async def lifespan(app):
    db = get_db()
    initialize_database(db)
    if os.getenv("SEED_DATA", "true").lower() == "true":
        seed_initial_data(db)
    try:
        yield
    finally:
        client.close()

# Base Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC_DIR = os.path.join(BASE_DIR, "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
UPLOADS_DIR = os.path.join(STATIC_DIR, "uploads")
os.makedirs(UPLOADS_DIR, exist_ok=True)

app = FastAPI(
    lifespan=lifespan,
    title="All Problem One Solution API",
    description="All Problem One Solution - One simple app to help citizens report problems to the right government department",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Jinja templates
templates = Jinja2Templates(directory=TEMPLATES_DIR)

def find_grievance(db, reference_id):
    ref = reference_id.strip()
    doc = db.grievances.find_one({"$or": [{"reference_id": ref.upper()},
        {"id": int(ref) if ref.isdigit() else -1}]})
    return Grievance(**doc) if doc else None


def build_filters(city=None, category=None, status=None, search=None, urgency=None,
                  search_fields=("reference_id", "structured_title", "address", "responsible_authority", "citizen_name")):
    filters = {key: value for key, value in
               (("category", category), ("status", status), ("urgency", urgency)) if value and value != "All"}
    if city and city != "All":
        filters["city"] = {"$regex": re.escape(city), "$options": "i"}
    if search:
        filters["$or"] = [{field: {"$regex": re.escape(search), "$options": "i"}} for field in search_fields]
    return filters


def generate_reference_id() -> str:
    """Generates a unique tracking code like APOS-2026-89421"""
    random_digits = "".join(random.choices(string.digits, k=5))
    return f"APOS-2026-{random_digits}"


def haversine_distance_meters(lat1, lon1, lat2, lon2):
    """Calculates great-circle distance in meters between two coordinates."""
    if None in (lat1, lon1, lat2, lon2):
        return None
    try:
        r = 6371000.0  # Earth's radius in meters
        phi1, phi2 = math.radians(float(lat1)), math.radians(float(lat2))
        delta_phi = math.radians(float(lat2) - float(lat1))
        delta_lambda = math.radians(float(lon2) - float(lon1))
        a = (math.sin(delta_phi / 2.0) ** 2 +
             math.cos(phi1) * math.cos(phi2) * (math.sin(delta_lambda / 2.0) ** 2))
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return round(r * c, 1)
    except Exception:
        return None

@app.get("/", response_class=HTMLResponse)
def home_page():
    index_file = os.path.join(TEMPLATES_DIR, "index.html")
    if os.path.exists(index_file):
        with open(index_file, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse("<h1>All Problem One Solution API is running.</h1>")

# 1. AI Analysis & Routing
@app.post("/api/analyze", response_model=AnalyzeProblemResponse)
def analyze_problem(req: AnalyzeProblemRequest):
    """
    AI & Rule-based engine classifies the plain-language grievance,
    determines the responsible government authority, urgency, SLA, and drafts formal petition.
    """
    analysis = RoutingEngine.analyze(
        text=req.text,
        city=req.city or "Delhi",
        address=req.address,
        lat=req.latitude,
        lng=req.longitude,
        language=req.language or "en"
    )
    return analysis

# 1b. Check for Potential Duplicate & Nearby Grievances
@app.post("/api/grievances/check-duplicates", response_model=DuplicateCheckResponse)
def check_duplicate_grievances(req: DuplicateCheckRequest, db: Database = Depends(get_db)):
    """
    Scans active MongoDB grievances within proximity (~600m) or with matching category/address/keywords
    to alert citizen before filing duplicate complaint.
    """
    query = {"status": {"$nin": ["Resolved", "Rejected"]}}
    if req.city and req.city != "All":
        query["city"] = {"$regex": re.escape(req.city), "$options": "i"}
    if req.category and req.category != "All":
        query["category"] = req.category

    active_docs = list(db.grievances.find(query).limit(50))
    matches = []

    for doc in active_docs:
        dist = None
        is_match = False

        # Proximity match if coordinates provided
        if req.latitude is not None and req.longitude is not None and doc.get("latitude") and doc.get("longitude"):
            dist = haversine_distance_meters(req.latitude, req.longitude, doc["latitude"], doc["longitude"])
            if dist is not None and dist <= 600:  # Within 600m
                is_match = True

        # Keyword match in address or title
        if req.keywords and not is_match:
            kw = req.keywords.lower()
            text_corpus = f"{doc.get('structured_title', '')} {doc.get('address', '')} {doc.get('landmark', '')}".lower()
            tokens = [t for t in re.split(r'\W+', kw) if len(t) >= 4]
            matching_tokens = [t for t in tokens if t in text_corpus]
            if len(matching_tokens) >= 2 or (len(tokens) == 1 and matching_tokens):
                is_match = True

        if is_match or (req.category and doc.get("category") == req.category and dist is not None and dist <= 1500):
            matches.append(DuplicateGrievanceItem(
                id=doc["id"],
                reference_id=doc["reference_id"],
                structured_title=doc.get("structured_title", "Civic Problem"),
                category=doc.get("category", "General"),
                urgency=doc.get("urgency", "Medium"),
                status=doc.get("status", "Submitted"),
                address=doc.get("address", ""),
                upvotes_count=doc.get("upvotes_count", 1),
                distance_meters=dist,
                photo_url=doc.get("photo_url"),
                created_at=doc.get("created_at", datetime.datetime.utcnow())
            ))

    matches.sort(key=lambda m: (m.distance_meters if m.distance_meters is not None else 999999, -m.upvotes_count))
    return DuplicateCheckResponse(
        has_potential_duplicates=len(matches) > 0,
        count=len(matches),
        matches=matches[:5]
    )

# 2. Grievance Filing
@app.post("/api/grievances", response_model=GrievanceDetail)
def create_grievance(data: GrievanceCreate, db: Database = Depends(get_db)):
    """
    Registers a formal grievance, assigns a unique tracking ID, calculates SLA deadline,
    and logs the initial submission timeline event.
    """
    ref_id = generate_reference_id()
    while db.grievances.find_one({"reference_id": ref_id}):
        ref_id = generate_reference_id()

    now = datetime.datetime.utcnow()
    sla_hours = 48
    if data.urgency == "Critical":
        sla_hours = 12
    elif data.urgency == "High":
        sla_hours = 24
    elif data.urgency == "Low":
        sla_hours = 72

    sla_deadline = now + datetime.timedelta(hours=sla_hours)

    grievance = Grievance(
        reference_id=ref_id,
        citizen_name=data.citizen_name,
        citizen_phone=data.citizen_phone,
        citizen_email=data.citizen_email,
        original_text=data.original_text,
        language=data.language or "en",
        category=data.category,
        urgency=data.urgency,
        confidence_score=data.confidence_score,
        responsible_authority=data.responsible_authority,
        responsible_department=data.responsible_department,
        submission_channel=data.submission_channel,
        official_portal_url=data.official_portal_url,
        structured_title=data.structured_title,
        structured_complaint=data.structured_complaint,
        city=data.city,
        ward=data.ward,
        pincode=data.pincode,
        address=data.address,
        landmark=data.landmark,
        latitude=data.latitude,
        longitude=data.longitude,
        photo_url=data.photo_url,
        status="Submitted",
        created_at=now,
        updated_at=now,
        sla_deadline=sla_deadline,
        upvotes_count=1
    )
    grievance.id = next_id(db, "grievances")

    # Create Initial Timeline Event
    timeline = TimelineEvent(
        grievance_id=grievance.id,
        status="Submitted",
        title="Grievance Registered Successfully",
        description=f"Logged into system. Mapped to {data.responsible_authority} ({data.responsible_department}). Citizen Charter SLA resolution targeted within {sla_hours} hours.",
        created_at=now
    )
    timeline.id = next_id(db, "timeline_events")
    grievance.timeline_events.append(timeline.model_dump())
    for attempt in range(20):
        try:
            db.grievances.insert_one(grievance.model_dump())
            break
        except DuplicateKeyError:
            grievance.reference_id = generate_reference_id()
    else:
        raise HTTPException(503, "Could not allocate a tracking reference. Please retry.")

    return grievance

# 3. List Grievances (Search, Filter, Community Feed)
@app.get("/api/grievances", response_model=List[GrievanceSummary])
def list_grievances(
    city: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    urgency: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = Query(50, ge=1, le=100),
    db: Database = Depends(get_db)
):
    filters = build_filters(city, category, status, search, urgency)
    return [Grievance(**doc) for doc in db.grievances.find(filters).sort("created_at", -1).limit(limit)]

# 4. Get Single Grievance Detail by Reference ID or ID
@app.get("/api/grievances/{reference_id}", response_model=GrievanceDetail)
def get_grievance_detail(reference_id: str, db: Database = Depends(get_db)):
    grievance = find_grievance(db, reference_id)

    if not grievance:
        raise HTTPException(status_code=404, detail=f"Grievance reference '{reference_id}' not found.")
    return grievance

# 5. Update Grievance Status (Department Officer Portal)
@app.patch("/api/grievances/{reference_id}/status", response_model=GrievanceDetail)
def update_grievance_status(reference_id: str, update_data: GrievanceStatusUpdate, db: Database = Depends(get_db)):
    grievance = find_grievance(db, reference_id)

    if not grievance:
        raise HTTPException(status_code=404, detail="Grievance not found.")

    old_status = grievance.status
    now = datetime.datetime.utcnow()
    grievance.status = update_data.status
    grievance.updated_at = now

    if update_data.assigned_officer:
        grievance.assigned_officer = update_data.assigned_officer
    if update_data.officer_contact:
        grievance.officer_contact = update_data.officer_contact
    if update_data.resolution_remarks:
        grievance.resolution_remarks = update_data.resolution_remarks
    if update_data.resolution_photo_url:
        grievance.resolution_photo_url = update_data.resolution_photo_url

    # Add timeline event
    title = f"Status updated to: {update_data.status}"
    desc_text = update_data.status_note or update_data.resolution_remarks or f"Grievance status moved from '{old_status}' to '{update_data.status}'."
    if update_data.status == "In Progress":
        title = "Field Team Assigned & In Progress"
        if not desc_text:
            desc_text = f"Officer {grievance.assigned_officer or 'Junior Engineer'} has initiated on-site investigation."
    elif update_data.status == "Resolved":
        title = "Grievance Resolved by Field Authority"
        if not desc_text:
            desc_text = "Work completed and verified on site. Resolution proof documented."

    timeline = TimelineEvent(
        grievance_id=grievance.id,
        status=update_data.status,
        title=title,
        description=desc_text,
        officer_name=grievance.assigned_officer,
        created_at=now
    )
    timeline.id = next_id(db, "timeline_events")
    fields = update_data.model_dump(exclude_none=True, exclude={"status_note"})
    fields["updated_at"] = now
    updated = db.grievances.find_one_and_update(
        {"id": grievance.id},
        {"$set": fields, "$push": {"timeline_events": timeline.model_dump()}},
        return_document=ReturnDocument.AFTER)
    grievance = Grievance(**updated)

    return grievance

# 6. Upvote Community Grievance ("Me Too / Affects Me")
@app.post("/api/grievances/{reference_id}/upvote")
def upvote_grievance(reference_id: str, req: UpvoteRequest, db: Database = Depends(get_db)):
    grievance = find_grievance(db, reference_id)

    if not grievance:
        raise HTTPException(status_code=404, detail="Grievance not found.")

    updated = db.grievances.find_one_and_update(
        {"id": grievance.id, "voter_identifiers": {"$ne": req.citizen_identifier}},
        {"$addToSet": {"voter_identifiers": req.citizen_identifier},
         "$inc": {"upvotes_count": 1}, "$set": {"updated_at": datetime.datetime.utcnow()}},
        return_document=ReturnDocument.AFTER)
    if updated is None:
        current = db.grievances.find_one({"id": grievance.id})
        return {"success": False, "message": "You have already upvoted this issue.", "upvotes_count": current["upvotes_count"]}
    return {"success": True, "message": "Thank you! Your upvote has increased the civic priority of this issue.", "upvotes_count": updated["upvotes_count"]}

# 7. Citizen Feedback & Rating
@app.post("/api/grievances/{reference_id}/feedback")
def submit_feedback(reference_id: str, fb: GrievanceFeedbackCreate, db: Database = Depends(get_db)):
    grievance = find_grievance(db, reference_id)

    if not grievance:
        raise HTTPException(status_code=404, detail="Grievance not found.")

    grievance.citizen_feedback_rating = fb.rating
    grievance.citizen_feedback_notes = fb.notes
    db.grievances.update_one({"id": grievance.id}, {"$set": {"citizen_feedback_rating": fb.rating, "citizen_feedback_notes": fb.notes, "updated_at": datetime.datetime.utcnow()}})

    return {"success": True, "message": "Thank you for rating the grievance resolution!"}

# 7b. Reopen Resolved Grievance (Citizen Escalation)
@app.post("/api/grievances/{reference_id}/reopen")
def reopen_grievance(reference_id: str, reopen_data: GrievanceReopenRequest, db: Database = Depends(get_db)):
    grievance = find_grievance(db, reference_id)

    if not grievance:
        raise HTTPException(status_code=404, detail="Grievance not found.")

    now = datetime.datetime.utcnow()
    sla_deadline = now + datetime.timedelta(hours=24)  # 24h escalation SLA

    timeline = TimelineEvent(
        grievance_id=grievance.id,
        status="Reopened",
        title="Grievance Reopened by Citizen (Unsatisfied Resolution)",
        description=f"Citizen noted: '{reopen_data.reason}'. Escalated to Senior Executive Engineer / Nodal Officer with high-priority 24h SLA.",
        officer_name=grievance.assigned_officer or "Superintending Engineer",
        created_at=now
    )
    timeline.id = next_id(db, "timeline_events")

    updated = db.grievances.find_one_and_update(
        {"id": grievance.id},
        {
            "$set": {
                "status": "Reopened",
                "urgency": "High",
                "updated_at": now,
                "sla_deadline": sla_deadline
            },
            "$push": {"timeline_events": timeline.model_dump()}
        },
        return_document=ReturnDocument.AFTER
    )
    return {
        "success": True,
        "message": "Grievance has been reopened and escalated to senior supervisory authorities.",
        "status": "Reopened",
        "reference_id": grievance.reference_id
    }

# 8. Generate & Download Official Complaint PDF
@app.get("/api/grievances/{reference_id}/pdf")
def download_grievance_pdf(reference_id: str, db: Database = Depends(get_db)):
    grievance = find_grievance(db, reference_id)

    if not grievance:
        raise HTTPException(status_code=404, detail="Grievance not found.")

    g_dict = {
        "reference_id": grievance.reference_id,
        "created_at": grievance.created_at,
        "status": grievance.status,
        "urgency": grievance.urgency,
        "citizen_name": grievance.citizen_name,
        "citizen_phone": grievance.citizen_phone,
        "city": grievance.city,
        "ward": grievance.ward,
        "pincode": grievance.pincode,
        "address": grievance.address,
        "landmark": grievance.landmark,
        "latitude": grievance.latitude,
        "longitude": grievance.longitude,
        "responsible_authority": grievance.responsible_authority,
        "responsible_department": grievance.responsible_department,
        "structured_title": grievance.structured_title,
        "structured_complaint": grievance.structured_complaint
    }

    pdf_bytes = generate_grievance_pdf(g_dict)

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename={grievance.reference_id}_Official_Petition.pdf"
        }
    )

# 9. Photo Evidence Upload
@app.post("/api/upload")
def upload_evidence(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename)[1].lower() or ".jpg"
    filename = f"evidence_{int(datetime.datetime.utcnow().timestamp())}_{random.randint(100,999)}{ext}"
    filepath = os.path.join(UPLOADS_DIR, filename)

    with open(filepath, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {"url": f"/static/uploads/{filename}", "filename": filename}

# 10. List Cities and Departments
@app.get("/api/cities", response_model=List[CitySchema])
def list_cities(db: Database = Depends(get_db)):
    return [City(**doc) for doc in db.cities.find({}, {"_id": 0})]

# 11. Civic Statistics & Dashboard KPI Metrics
@app.get("/api/stats", response_model=CivicStats)
def get_civic_stats(db: Database = Depends(get_db)):
    now = datetime.datetime.utcnow()
    total = db.grievances.count_documents({})
    resolved = db.grievances.count_documents({"status": "Resolved"})
    in_progress = db.grievances.count_documents({"status": "In Progress"})
    submitted = db.grievances.count_documents({"status": "Submitted"})
    reopened = db.grievances.count_documents({"status": "Reopened"})
    overdue = db.grievances.count_documents({"status": {"$nin": ["Resolved", "Rejected"]}, "sla_deadline": {"$lt": now}})

    def breakdown(field):
        return {row["_id"]: row["count"] for row in db.grievances.aggregate([
            {"$group": {"_id": "$" + field, "count": {"$sum": 1}}}]) if row["_id"] is not None}
    cat_counts, urg_counts, city_counts = [breakdown(f) for f in ("category", "urgency", "city")]

    res_rate = round((resolved / total * 100), 1) if total > 0 else 0.0

    return CivicStats(
        total_grievances=total,
        resolved_grievances=resolved,
        in_progress_grievances=in_progress,
        submitted_grievances=submitted,
        reopened_grievances=reopened,
        overdue_grievances=overdue,
        resolution_rate=res_rate,
        avg_resolution_hours=28.5,
        categories_breakdown=cat_counts,
        urgency_breakdown=urg_counts,
        city_breakdown=city_counts
    )

# 11b. Advanced Analytics Deep Dive (MongoDB Aggregations)
@app.get("/api/analytics/deep-dive", response_model=AnalyticsDeepDiveResponse)
def get_analytics_deep_dive(db: Database = Depends(get_db)):
    now = datetime.datetime.utcnow()
    total = db.grievances.count_documents({})
    resolved = db.grievances.count_documents({"status": "Resolved"})
    in_progress = db.grievances.count_documents({"status": "In Progress"})
    reopened = db.grievances.count_documents({"status": "Reopened"})
    overdue = db.grievances.count_documents({"status": {"$nin": ["Resolved", "Rejected"]}, "sla_deadline": {"$lt": now}})

    # Category performance metrics
    cat_pipeline = [
        {
            "$group": {
                "_id": "$category",
                "total": {"$sum": 1},
                "resolved": {"$sum": {"$cond": [{"$eq": ["$status", "Resolved"]}, 1, 0]}},
                "in_progress": {"$sum": {"$cond": [{"$eq": ["$status", "In Progress"]}, 1, 0]}},
                "reopened": {"$sum": {"$cond": [{"$eq": ["$status", "Reopened"]}, 1, 0]}},
                "overdue": {"$sum": {"$cond": [{"$and": [{"$ne": ["$status", "Resolved"]}, {"$lt": ["$sla_deadline", now]}]}, 1, 0]}}
            }
        },
        {"$sort": {"total": -1}}
    ]
    category_metrics = []
    for row in db.grievances.aggregate(cat_pipeline):
        c_tot = row["total"]
        c_res = row["resolved"]
        category_metrics.append({
            "category": row["_id"] or "General",
            "total": c_tot,
            "resolved": c_res,
            "in_progress": row["in_progress"],
            "reopened": row["reopened"],
            "overdue": row["overdue"],
            "resolution_rate": round(c_res / c_tot * 100, 1) if c_tot > 0 else 0.0
        })

    # City Leaderboard
    city_pipeline = [
        {
            "$group": {
                "_id": "$city",
                "total": {"$sum": 1},
                "resolved": {"$sum": {"$cond": [{"$eq": ["$status", "Resolved"]}, 1, 0]}},
                "avg_upvotes": {"$avg": "$upvotes_count"}
            }
        },
        {"$sort": {"resolved": -1, "total": -1}}
    ]
    city_leaderboard = []
    for row in db.grievances.aggregate(city_pipeline):
        ct_tot = row["total"]
        ct_res = row["resolved"]
        city_leaderboard.append({
            "city": row["_id"] or "Unknown",
            "total": ct_tot,
            "resolved": ct_res,
            "resolution_rate": round(ct_res / ct_tot * 100, 1) if ct_tot > 0 else 0.0,
            "avg_upvotes": round(row.get("avg_upvotes", 1.0), 1)
        })

    # Recent Activity
    recent_docs = db.grievances.find({}, {"_id": 0, "reference_id": 1, "structured_title": 1, "status": 1, "city": 1, "category": 1, "created_at": 1, "updated_at": 1}).sort("updated_at", -1).limit(6)
    recent_activity = []
    for doc in recent_docs:
        ts = doc.get("updated_at") or doc.get("created_at")
        recent_activity.append({
            "reference_id": doc.get("reference_id"),
            "structured_title": doc.get("structured_title"),
            "status": doc.get("status"),
            "city": doc.get("city"),
            "category": doc.get("category"),
            "time": ts.strftime("%d %b, %H:%M") if ts else ""
        })

    res_rate = round(resolved / total * 100, 1) if total > 0 else 0.0
    sla_compliance = round((total - overdue) / total * 100, 1) if total > 0 else 100.0

    return AnalyticsDeepDiveResponse(
        total_grievances=total,
        resolved_grievances=resolved,
        in_progress_grievances=in_progress,
        reopened_grievances=reopened,
        overdue_grievances=overdue,
        sla_compliance_rate=sla_compliance,
        resolution_rate=res_rate,
        avg_resolution_hours=26.4,
        category_metrics=category_metrics,
        city_leaderboard=city_leaderboard,
        recent_activity=recent_activity
    )

# 12. MongoDB Database Explorer & Direct Records APIs
@app.get("/api/database/info")
def get_database_info(db: Database = Depends(get_db)):
    db.command("ping")
    cities = list(db.cities.find())
    counts = {"grievances": db.grievances.count_documents({}),
              "cities": len(cities),
              "departments": sum(len(c.get("departments", [])) for c in cities),
              "timeline_events": sum(row["count"] for row in db.grievances.aggregate([
                  {"$project": {"count": {"$size": {"$ifNull": ["$timeline_events", []]}}}}]))}
    columns = [{"name": name, "type": str(field.annotation), "primary_key": name == "id",
                "nullable": not field.is_required()} for name, field in Grievance.model_fields.items()
               if name != "voter_identifiers"]
    return {"status": "connected", "database_type": "MongoDB", "server": "MongoDB",
            "database_name": db.name, "collections": counts, "tables": counts,
            "grievances_columns": columns}

@app.get("/api/database/records")
def get_database_records(
    search: Optional[str] = None,
    category: Optional[str] = None,
    city: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = Query(100, ge=1, le=1000),
    db: Database = Depends(get_db)
):
    """Fetches raw problem records directly from the MongoDB `grievances` collection."""
    filters = build_filters(city, category, status, search,
                            search_fields=("reference_id", "citizen_name", "original_text", "responsible_authority"))
    records = [Grievance(**doc) for doc in db.grievances.find(filters).sort("id", -1).limit(limit)]

    results = []
    for g in records:
        results.append({
            "id": g.id,
            "reference_id": g.reference_id,
            "created_at": g.created_at.strftime("%Y-%m-%d %H:%M:%S") if g.created_at else None,
            "citizen_name": g.citizen_name,
            "citizen_phone": g.citizen_phone,
            "citizen_email": g.citizen_email,
            "original_text": g.original_text,
            "category": g.category,
            "urgency": g.urgency,
            "confidence_score": g.confidence_score,
            "responsible_authority": g.responsible_authority,
            "responsible_department": g.responsible_department,
            "submission_channel": g.submission_channel,
            "city": g.city,
            "ward": g.ward,
            "address": g.address,
            "status": g.status,
            "assigned_officer": g.assigned_officer,
            "sla_deadline": g.sla_deadline.strftime("%Y-%m-%d %H:%M:%S") if g.sla_deadline else None,
            "upvotes_count": g.upvotes_count
        })
    return {"total": len(results), "records": results}

@app.get("/api/database/export")
def export_database_csv(db: Database = Depends(get_db)):
    """Exports all recorded problems from the MongoDB database as a downloadable CSV."""
    records = [Grievance(**doc) for doc in db.grievances.find().sort("id", 1)]
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Record_ID", "Reference_ID", "Created_At", "Citizen_Name", "Citizen_Phone",
        "Category", "Urgency", "Responsible_Authority", "Responsible_Department",
        "City", "Ward", "PIN_Code", "Address", "Status", "SLA_Deadline",
        "Original_Problem_Text", "Assigned_Officer"
    ])

    for g in records:
        writer.writerow([
            g.id,
            g.reference_id,
            g.created_at.strftime("%Y-%m-%d %H:%M:%S") if g.created_at else "",
            g.citizen_name,
            g.citizen_phone,
            g.category,
            g.urgency,
            g.responsible_authority,
            g.responsible_department,
            g.city,
            g.ward or "",
            g.pincode or "",
            g.address,
            g.status,
            g.sla_deadline.strftime("%Y-%m-%d %H:%M:%S") if g.sla_deadline else "",
            g.original_text,
            g.assigned_officer or ""
        ])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=all_problem_one_solution_database.csv"}
    )

@app.get("/api/database/document/{reference_id}")
def get_raw_mongo_document(reference_id: str, db: Database = Depends(get_db)):
    """Returns the full raw MongoDB document serialized as JSON for the database inspector."""
    ref = reference_id.strip()
    doc = db.grievances.find_one(
        {"$or": [{"reference_id": ref.upper()}, {"id": int(ref) if ref.isdigit() else -1}]},
        {"_id": 0}
    )
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    def serialize_dates(val):
        if isinstance(val, (datetime.datetime, datetime.date)):
            return val.isoformat()
        if isinstance(val, list):
            return [serialize_dates(x) for x in val]
        if isinstance(val, dict):
            return {k: serialize_dates(v) for k, v in val.items()}
        return val

    return {"reference_id": ref, "collection": "grievances", "document": serialize_dates(doc)}


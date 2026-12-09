import datetime
from pymongo.database import Database
from .database import next_id
from .models import City, Department, Grievance, TimelineEvent, Upvote

INITIAL_CITIES = [
    {
        "name": "Delhi",
        "state": "Delhi NCR",
        "default_lat": 28.6139,
        "default_lng": 77.2090,
        "municipal_body_name": "Municipal Corporation of Delhi (MCD) / NDMC",
        "portal_url": "https://mcdonline.nic.in",
        "helpline": "155305 / 311",
        "departments": [
            {"code": "MCD_PWD", "name": "MCD & PWD Road Engineering Wing", "category": "potholes", "jurisdiction": "Municipal & Arterial Roads across Delhi", "nodal_officer_name": "Er. Rajesh Sharma (Chief Engineer)", "contact_phone": "011-23225211", "sla_hours": 48},
            {"code": "MCD_DEMS", "name": "Department of Environment Management Services (DEMS)", "category": "garbage", "jurisdiction": "Solid Waste & Sanitation in all MCD Zones", "nodal_officer_name": "Dr. Sunita Verma (Director Sanitation)", "contact_phone": "011-23226140", "sla_hours": 24},
            {"code": "DJB_WATER", "name": "Delhi Jal Board (DJB)", "category": "water_supply", "jurisdiction": "Water Supply & Distribution Infrastructure", "nodal_officer_name": "Er. Alok Saxena (Superintending Engineer)", "contact_phone": "1916 / 011-23538495", "sla_hours": 36},
            {"code": "MCD_ELEC", "name": "MCD Electrical & BSES / TP-DDL Coordination", "category": "streetlights", "jurisdiction": "Streetlighting & High-Mast Lighting", "nodal_officer_name": "Er. Vivek Mehra (Executive Engineer)", "contact_phone": "19122", "sla_hours": 24},
            {"code": "DJB_SEWER", "name": "DJB Drainage & Sewerage Operations", "category": "drainage", "jurisdiction": "Stormwater drains and trunk sewer lines", "nodal_officer_name": "Er. Pradeep Gupta (Executive Engineer)", "contact_phone": "011-23528490", "sla_hours": 24},
            {"code": "DTP_TRAFFIC", "name": "Delhi Traffic Police Road Safety Cell", "category": "traffic_signals", "jurisdiction": "Traffic signals, blinkers and road signage", "nodal_officer_name": "ACP Manish Kumar", "contact_phone": "1095 / 011-25844444", "sla_hours": 12}
        ]
    },
    {
        "name": "Mumbai",
        "state": "Maharashtra",
        "default_lat": 19.0760,
        "default_lng": 72.8777,
        "municipal_body_name": "Brihanmumbai Municipal Corporation (BMC)",
        "portal_url": "https://portal.mcgm.gov.in",
        "helpline": "1916 / 022-22694727",
        "departments": [
            {"code": "BMC_ROADS", "name": "BMC Roads and Traffic Department", "category": "potholes", "jurisdiction": "All Ward Roads and Municipal Flyovers", "nodal_officer_name": "Er. Sanjay Deshmukh (Dy. Municipal Commissioner)", "contact_phone": "022-22691234", "sla_hours": 48},
            {"code": "BMC_SWM", "name": "BMC Solid Waste Management (SWM)", "category": "garbage", "jurisdiction": "Daily Garbage Collection & Waste Processing", "nodal_officer_name": "Dr. Pradnya Patil (Chief Engineer SWM)", "contact_phone": "022-22695678", "sla_hours": 24},
            {"code": "BMC_WATER", "name": "BMC Hydraulic Engineer's Department", "category": "water_supply", "jurisdiction": "Drinking Water Supply & Reservoirs", "nodal_officer_name": "Er. Anil Kadam (Hydraulic Engineer)", "contact_phone": "022-22697890", "sla_hours": 36},
            {"code": "BMC_SWD", "name": "BMC Storm Water Drains (SWD) Dept", "category": "drainage", "jurisdiction": "Nallas, Drains and Monsoon Waterlogging", "nodal_officer_name": "Er. Rahul Shinde (Chief Engineer SWD)", "contact_phone": "022-22693456", "sla_hours": 24},
            {"code": "BMC_ELEC", "name": "BMC Mechanical & Electrical / Adani / BEST", "category": "streetlights", "jurisdiction": "Street Lighting and Public Poles", "nodal_officer_name": "Er. Nitin Shinde", "contact_phone": "19122", "sla_hours": 24}
        ]
    },
    {
        "name": "Bengaluru",
        "state": "Karnataka",
        "default_lat": 12.9716,
        "default_lng": 77.5946,
        "municipal_body_name": "Bruhat Bengaluru Mahanagara Palike (BBMP)",
        "portal_url": "https://bbmp.gov.in",
        "helpline": "1533 / 080-22660000",
        "departments": [
            {"code": "BBMP_ROADS", "name": "BBMP Major Roads & Infrastructure Division", "category": "potholes", "jurisdiction": "City Arterial & Ward Roads (Raste Gundi Portal)", "nodal_officer_name": "Er. B.S. Prahlad (Chief Engineer)", "contact_phone": "080-22975555", "sla_hours": 48},
            {"code": "BBMP_SWM", "name": "BBMP Solid Waste Management Special Wing", "category": "garbage", "jurisdiction": "Micro-plan Garbage Collection across 198 Wards", "nodal_officer_name": "Dr. Harish Kumar (Special Commissioner)", "contact_phone": "080-22975666", "sla_hours": 24},
            {"code": "BWSSB_WATER", "name": "Bangalore Water Supply & Sewerage Board", "category": "water_supply", "jurisdiction": "Cauvery Water Supply and Metering", "nodal_officer_name": "Er. Suresh Murthy (Engineer-in-Chief)", "contact_phone": "1916 / 080-22238888", "sla_hours": 36},
            {"code": "BESCOM_ELEC", "name": "BESCOM & BBMP Electrical Division", "category": "streetlights", "jurisdiction": "Streetlights and Transformer Maintenance", "nodal_officer_name": "Er. R. Ramesh (Executive Engineer)", "contact_phone": "1912", "sla_hours": 24},
            {"code": "BBMP_SWD", "name": "BBMP Storm Water Drain Division", "category": "drainage", "jurisdiction": "Primary and Secondary Rajakaluve Drains", "nodal_officer_name": "Er. Mohan Raj (Executive Engineer)", "contact_phone": "080-22975777", "sla_hours": 24}
        ]
    },
    {
        "name": "Pune",
        "state": "Maharashtra",
        "default_lat": 18.5204,
        "default_lng": 73.8567,
        "municipal_body_name": "Pune Municipal Corporation (PMC)",
        "portal_url": "https://pmc.gov.in",
        "helpline": "1800-1030-222",
        "departments": [
            {"code": "PMC_ROADS", "name": "PMC Road Department", "category": "potholes", "jurisdiction": "Municipal Roads across Pune City", "nodal_officer_name": "Er. Aniruddha Pawaskar", "contact_phone": "020-25501000", "sla_hours": 48},
            {"code": "PMC_SWM", "name": "PMC Solid Waste Management", "category": "garbage", "jurisdiction": "Door-to-door SWaCH Waste collection", "nodal_officer_name": "Dr. Ketaki Gokhale", "contact_phone": "020-25501111", "sla_hours": 24},
            {"code": "PMC_WATER", "name": "PMC Water Supply Dept", "category": "water_supply", "jurisdiction": "Drinking water pipelines and pumping stations", "nodal_officer_name": "Er. Nandkishor Jagtap", "contact_phone": "020-25501222", "sla_hours": 36}
        ]
    },
    {
        "name": "Hyderabad",
        "state": "Telangana",
        "default_lat": 17.3850,
        "default_lng": 78.4867,
        "municipal_body_name": "Greater Hyderabad Municipal Corporation (GHMC)",
        "portal_url": "https://ghmc.gov.in",
        "helpline": "040-21111111",
        "departments": [
            {"code": "GHMC_ROADS", "name": "GHMC Engineering & CRMP Wing", "category": "potholes", "jurisdiction": "Comprehensive Road Maintenance Program", "nodal_officer_name": "Er. Ziauddin (Chief Engineer)", "contact_phone": "040-23225397", "sla_hours": 48},
            {"code": "GHMC_SWM", "name": "GHMC Health & Sanitation Wing", "category": "garbage", "jurisdiction": "Swachh Auto Tipper collection & DVP points", "nodal_officer_name": "Dr. Padmaja (Chief Medical Officer)", "contact_phone": "040-23225398", "sla_hours": 24},
            {"code": "HMWSSB_WATER", "name": "HMWSSB Water Supply & Sewerage", "category": "water_supply", "jurisdiction": "Drinking water and sewerage network in Hyderabad", "nodal_officer_name": "Er. Sudarshan (Director Operations)", "contact_phone": "155313", "sla_hours": 36}
        ]
    },
    {
        "name": "Chennai",
        "state": "Tamil Nadu",
        "default_lat": 13.0827,
        "default_lng": 80.2707,
        "municipal_body_name": "Greater Chennai Corporation (GCC)",
        "portal_url": "https://chennaicorporation.gov.in",
        "helpline": "1913",
        "departments": [
            {"code": "GCC_ROADS", "name": "GCC Bus Route Roads & Special Projects", "category": "potholes", "jurisdiction": "Interior and Bus Route Roads in 15 Zones", "nodal_officer_name": "Er. S. Rajendran", "contact_phone": "044-25619200", "sla_hours": 48},
            {"code": "GCC_SWM", "name": "GCC Solid Waste Management", "category": "garbage", "jurisdiction": "Urbaser Sumeet & Ramky waste collection", "nodal_officer_name": "Dr. N. Murugesh", "contact_phone": "044-25619300", "sla_hours": 24},
            {"code": "CMWSSB_WATER", "name": "Chennai MetroWater (CMWSSB)", "category": "water_supply", "jurisdiction": "Water Supply & Desalination distribution", "nodal_officer_name": "Er. K. Balasubramanian", "contact_phone": "044-45674567", "sla_hours": 36}
        ]
    }
]

SAMPLE_GRIEVANCES = [
    {
        "reference_id": "APOS-2026-1001",
        "citizen_name": "Aarav Sharma",
        "citizen_phone": "+91 98112 34567",
        "citizen_email": "aarav.sharma@example.com",
        "original_text": "There is a large dangerous pothole right in front of DAV Public School main gate on Vikas Marg. Vehicles and school buses are swerving dangerously, two scooter riders fell down yesterday.",
        "language": "en",
        "category": "potholes",
        "urgency": "High",
        "confidence_score": 0.96,
        "responsible_authority": "Municipal Corporation of Delhi (MCD) / PWD Delhi",
        "responsible_department": "Roads & Highway Maintenance Division",
        "submission_channel": "All Problem One Solution Direct",
        "official_portal_url": "https://mcdonline.nic.in",
        "structured_title": "[URGENT] Deep Pothole & Road Hazard in front of DAV Public School, Vikas Marg",
        "structured_complaint": (
            "To The Executive Engineer, Roads Maintenance Division, MCD Delhi.\n\n"
            "Subject: Urgent Road Repair Request - Dangerous Pothole near DAV School Gate.\n\n"
            "Dear Officer, A hazardous depression/pothole (approx 3 ft wide, 6 inches deep) has developed "
            "on Vikas Marg right outside the school gate. It poses immediate threat of grievous injuries to school children and commuters. "
            "Kindly dispatch the quick-reaction asphalt repair team immediately under Citizen Charter 48-hour SLA.\n\n"
            "Complainant: Aarav Sharma, Vikas Marg Resident Association."
        ),
        "city": "Delhi",
        "ward": "Ward 24 (Laxmi Nagar / Preet Vihar)",
        "pincode": "110092",
        "address": "Vikas Marg, Opposite DAV Public School, Shakarpur / Laxmi Nagar",
        "landmark": "Near Nirman Vihar Metro Station Gate No 2",
        "latitude": 28.6328,
        "longitude": 77.2882,
        "photo_url": "https://images.unsplash.com/photo-1515162816999-a0c47dc192f7?w=800&auto=format&fit=crop&q=60",
        "status": "In Progress",
        "assigned_officer": "Er. Rajesh Sharma (Assistant Engineer)",
        "officer_contact": "011-23225211",
        "resolution_remarks": "Inspection completed by Junior Engineer. Asphalt mix patch vehicle scheduled for tonight at 11:30 PM to minimize traffic disruption.",
        "upvotes_count": 42,
        "created_hours_ago": 18,
        "timeline": [
            {"status": "Submitted", "title": "Grievance Registered", "description": "Problem submitted via All Problem One Solution AI, classified as Potholes & Road Damage (High Urgency).", "hours_ago": 18},
            {"status": "Acknowledged", "title": "Acknowledged by MCD Central Control", "description": "Automated routing validated. Grievance ticket transferred to Shahdara South Zone Road Maintenance Division.", "hours_ago": 16},
            {"status": "In Progress", "title": "Field Officer Assigned & On-site Inspection", "description": "Er. Rajesh Sharma (AE) inspected the site. Pothole measured 1.1m x 0.8m. Cold-mix patch team dispatched.", "officer_name": "Er. Rajesh Sharma", "hours_ago": 6}
        ]
    },
    {
        "reference_id": "APOS-2026-1002",
        "citizen_name": "Priya Nair",
        "citizen_phone": "+91 98200 87654",
        "citizen_email": "priya.nair@example.com",
        "original_text": "Community dustbin overflowing on Linking Road corner for the past 4 days. Stray cattle and dogs are scattering waste across the road, terrible foul smell.",
        "language": "en",
        "category": "garbage",
        "urgency": "High",
        "confidence_score": 0.98,
        "responsible_authority": "Brihanmumbai Municipal Corporation (BMC)",
        "responsible_department": "Solid Waste Management (SWM) Dept",
        "submission_channel": "All Problem One Solution Direct",
        "official_portal_url": "https://swachhbharatmission.ddws.gov.in",
        "structured_title": "[URGENT] Solid Waste & Garbage Overflow on Linking Road Corner, Bandra West",
        "structured_complaint": (
            "To The Assistant Municipal Commissioner / Head of SWM, H-West Ward, BMC.\n\n"
            "Subject: Immediate Garbage Clearance & Disinfection Request at Linking Road.\n\n"
            "Respected Officer, Overflowing solid waste has accumulated on the sidewalk for over 96 hours, "
            "causing unbearable odor and attracting pests/animals. Immediate compactor truck deployment and lime powder sanitization requested."
        ),
        "city": "Mumbai",
        "ward": "H-West Ward (Bandra West)",
        "pincode": "400050",
        "address": "Corner of 24th Road and Linking Road, Bandra West",
        "landmark": "Near National College",
        "latitude": 19.0620,
        "longitude": 72.8347,
        "photo_url": "https://images.unsplash.com/photo-1605600659908-0ef719419d41?w=800&auto=format&fit=crop&q=60",
        "status": "Resolved",
        "assigned_officer": "Mr. Ashok Sawant (Sanitary Inspector)",
        "officer_contact": "022-26422311",
        "resolution_remarks": "BMC SWM Compactor Vehicle MH-01-CP-4910 cleared 2.4 metric tonnes of waste. Bin sanitized and sodium hypochlorite spray applied.",
        "resolution_photo_url": "https://images.unsplash.com/photo-1532996122724-e3c354a0b15b?w=800&auto=format&fit=crop&q=60",
        "citizen_feedback_rating": 5,
        "citizen_feedback_notes": "Thank you BMC and All Problem One Solution! The spot was completely cleared within 12 hours of filing.",
        "upvotes_count": 87,
        "created_hours_ago": 36,
        "timeline": [
            {"status": "Submitted", "title": "Grievance Registered", "description": "Grievance filed with photographic evidence.", "hours_ago": 36},
            {"status": "Acknowledged", "title": "Forwarded to H-West Ward Sanitation Cell", "description": "Sanitary Inspector Ashok Sawant assigned.", "hours_ago": 32},
            {"status": "In Progress", "title": "Compactor Truck Dispatched", "description": "Sanitation crew en route with vehicle MH-01-CP-4910.", "officer_name": "Mr. Ashok Sawant", "hours_ago": 20},
            {"status": "Resolved", "title": "Cleaned & Disinfected", "description": "Site inspected and verified spot clean. Resolution report uploaded.", "officer_name": "Mr. Ashok Sawant", "hours_ago": 12}
        ]
    },
    {
        "reference_id": "APOS-2026-1003",
        "citizen_name": "Karthik Subramanian",
        "citizen_phone": "+91 99000 12345",
        "citizen_email": "karthik.sub@example.com",
        "original_text": "Main water supply pipeline has burst on 100 Feet Road Indiranagar. Clean drinking water has been gushing onto the street for 6 hours.",
        "language": "en",
        "category": "water_supply",
        "urgency": "Critical",
        "confidence_score": 0.99,
        "responsible_authority": "Bangalore Water Supply and Sewerage Board (BWSSB)",
        "responsible_department": "Water Distribution Division",
        "submission_channel": "All Problem One Solution Direct",
        "official_portal_url": "https://bwssb.karnataka.gov.in",
        "structured_title": "[CRITICAL] Drinking Water Main Pipeline Burst on 100 Feet Road Indiranagar",
        "structured_complaint": (
            "To The Executive Engineer (East), BWSSB Bengaluru.\n\n"
            "Subject: Emergency Repair of Burst 300mm Feeder Line on 100 Ft Road.\n\n"
            "Respected Sir, High pressure clean water is flooding the street, depleting reservoir levels and risking low pressure across Indiranagar 1st Stage. "
            "Please isolate the valve and deploy emergency welding/clamp crew immediately."
        ),
        "city": "Bengaluru",
        "ward": "Ward 112 (Domlur / Indiranagar)",
        "pincode": "560038",
        "address": "100 Feet Road, Near 12th Main Junction, Indiranagar",
        "landmark": "Opposite Toit Brewpub",
        "latitude": 12.9719,
        "longitude": 77.6412,
        "photo_url": "https://images.unsplash.com/photo-1541888946425-d0fbb18086f6?w=800&auto=format&fit=crop&q=60",
        "status": "In Progress",
        "assigned_officer": "Er. B. Venkatesh (AEE East)",
        "officer_contact": "080-22238888",
        "resolution_remarks": "Sluice valve #4 isolated to prevent wastage. Excavation machine on site to replace damaged 300mm ductile iron pipe joint.",
        "upvotes_count": 64,
        "created_hours_ago": 8,
        "timeline": [
            {"status": "Submitted", "title": "Emergency Grievance Logged", "description": "AI identified critical category and water loss hazard.", "hours_ago": 8},
            {"status": "Acknowledged", "title": "BWSSB East Control Room Alerted", "description": "Emergency priority assigned with 6-hour SLA target.", "hours_ago": 7},
            {"status": "In Progress", "title": "Field Emergency Crew Mobilized", "description": "Excavator and repair crew deployed. Pipe replacement in progress.", "officer_name": "Er. B. Venkatesh", "hours_ago": 4}
        ]
    },
    {
        "reference_id": "APOS-2026-1004",
        "citizen_name": "Rohan Deshmukh",
        "citizen_phone": "+91 97654 32109",
        "citizen_email": "rohan.pune@example.com",
        "original_text": "Streetlights not working on FC Road near Goodluck Chowk for 5 consecutive nights. Complete dark stretch makes it unsafe for pedestrians and college students.",
        "language": "en",
        "category": "streetlights",
        "urgency": "High",
        "confidence_score": 0.97,
        "responsible_authority": "Pune Municipal Corporation (PMC) / MSEDCL",
        "responsible_department": "Electrical Dept",
        "submission_channel": "All Problem One Solution Direct",
        "official_portal_url": "https://pmc.gov.in",
        "structured_title": "[URGENT] Streetlights Blackout on Fergusson College Road near Goodluck Chowk",
        "structured_complaint": (
            "To The Executive Engineer (Electrical), Pune Municipal Corporation.\n\n"
            "Subject: Restoration of Streetlight Feeder Pillar on FC Road.\n\n"
            "Respected Sir, 8 consecutive LED poles from Goodluck Chowk towards FC Gate are non-functional due to underground cable/timer trip. "
            "Kindly inspect the feeder box and restore illumination."
        ),
        "city": "Pune",
        "ward": "Prabhag 14 (Shivajinagar / FC Road)",
        "pincode": "411004",
        "address": "Fergusson College Road, Near Goodluck Cafe, Shivajinagar",
        "landmark": "Goodluck Chowk",
        "latitude": 18.5246,
        "longitude": 73.8415,
        "photo_url": "https://images.unsplash.com/photo-1509198397868-475647b2a1e5?w=800&auto=format&fit=crop&q=60",
        "status": "Submitted",
        "upvotes_count": 29,
        "created_hours_ago": 4,
        "timeline": [
            {"status": "Submitted", "title": "Grievance Submitted", "description": "Grievance submitted via All Problem One Solution and queued for PMC Electrical maintenance.", "hours_ago": 4}
        ]
    }
]

def seed_initial_data(db: Database):
    # Check if cities already seeded

    # 1. Seed Cities and Departments
    for c_data in INITIAL_CITIES:
        if db.cities.find_one({"name": c_data["name"]}):
            continue
        city = City(
            name=c_data["name"],
            state=c_data["state"],
            default_lat=c_data["default_lat"],
            default_lng=c_data["default_lng"],
            municipal_body_name=c_data["municipal_body_name"],
            portal_url=c_data["portal_url"],
            helpline=c_data["helpline"]
        )
        city.id = next_id(db, "cities")

        for d_data in c_data.get("departments", []):
            dept = Department(
                city_id=city.id,
                code=d_data["code"],
                name=d_data["name"],
                category=d_data["category"],
                jurisdiction=d_data["jurisdiction"],
                nodal_officer_name=d_data.get("nodal_officer_name"),
                contact_phone=d_data.get("contact_phone"),
                sla_hours=d_data.get("sla_hours", 48)
            )
            dept.id = next_id(db, "departments")
            city.departments.append(dept.model_dump())

        db.cities.update_one({"name": city.name}, {"$setOnInsert": city.model_dump()}, upsert=True)

    # 2. Seed Sample Grievances & Timelines
    now = datetime.datetime.utcnow()
    for g_data in SAMPLE_GRIEVANCES:
        if db.grievances.find_one({"reference_id": g_data["reference_id"]}):
            continue
        created_time = now - datetime.timedelta(hours=g_data.get("created_hours_ago", 10))
        sla_deadline = created_time + datetime.timedelta(hours=48)
        
        grievance = Grievance(
            reference_id=g_data["reference_id"],
            citizen_name=g_data["citizen_name"],
            citizen_phone=g_data["citizen_phone"],
            citizen_email=g_data.get("citizen_email"),
            original_text=g_data["original_text"],
            language=g_data.get("language", "en"),
            category=g_data["category"],
            urgency=g_data.get("urgency", "Medium"),
            confidence_score=g_data.get("confidence_score", 0.95),
            responsible_authority=g_data["responsible_authority"],
            responsible_department=g_data["responsible_department"],
            submission_channel=g_data.get("submission_channel", "All Problem One Solution Direct"),
            official_portal_url=g_data.get("official_portal_url"),
            structured_title=g_data["structured_title"],
            structured_complaint=g_data["structured_complaint"],
            city=g_data["city"],
            ward=g_data.get("ward"),
            pincode=g_data.get("pincode"),
            address=g_data["address"],
            landmark=g_data.get("landmark"),
            latitude=g_data.get("latitude"),
            longitude=g_data.get("longitude"),
            photo_url=g_data.get("photo_url"),
            status=g_data["status"],
            assigned_officer=g_data.get("assigned_officer"),
            officer_contact=g_data.get("officer_contact"),
            resolution_remarks=g_data.get("resolution_remarks"),
            resolution_photo_url=g_data.get("resolution_photo_url"),
            citizen_feedback_rating=g_data.get("citizen_feedback_rating"),
            citizen_feedback_notes=g_data.get("citizen_feedback_notes"),
            upvotes_count=g_data.get("upvotes_count", 0),
            created_at=created_time,
            updated_at=now,
            sla_deadline=sla_deadline
        )
        grievance.id = next_id(db, "grievances")

        for t_data in g_data.get("timeline", []):
            t_time = now - datetime.timedelta(hours=t_data.get("hours_ago", 5))
            timeline_event = TimelineEvent(
                grievance_id=grievance.id,
                status=t_data["status"],
                title=t_data["title"],
                description=t_data["description"],
                officer_name=t_data.get("officer_name"),
                created_at=t_time
            )
            timeline_event.id = next_id(db, "timeline_events")
            grievance.timeline_events.append(timeline_event.model_dump())

        grievance.timeline_events.sort(key=lambda event: event["created_at"])
        db.grievances.update_one({"reference_id": grievance.reference_id}, {"$setOnInsert": grievance.model_dump()}, upsert=True)

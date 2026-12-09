import re
import os
from typing import Dict, Any, List, Optional

# Civic Knowledge Base: Categories, keywords in English & Hindi, routing rules, and Citizen Charter SLAs
CIVIC_TAXONOMY = {
    "potholes": {
        "name": "Road Damage & Potholes",
        "name_hi": "सड़क क्षति एवं गड्ढे",
        "keywords": [
            "pothole", "potholes", "crater", "broken road", "damaged road", "caved in",
            "footpath", "uneven road", "road crack", "asphalt", "tar road", "sinkhole",
            "gaddha", "gadde", "sadak", "khadda", "khadde", "rasta kharab", "tuta hua rasta",
            "गड्ढा", "गड्ढे", "सड़क टूटी", "रास्ता खराब", "फुटपाथ"
        ],
        "default_sla_hours": 48,
        "urgency_triggers": ["accident", "school", "hospital", "heavy traffic", "highway", "deep", "death", "bike slip", "scooter slip", "slipping", "fall", "gir gaya"],
        "department_code": "ROADS_PWD",
        "authority_templates": {
            "Delhi": {"authority": "Municipal Corporation of Delhi (MCD) / PWD Delhi", "dept": "Roads & Highway Maintenance Division", "portal": "https://mcdonline.nic.in"},
            "Mumbai": {"authority": "Brihanmumbai Municipal Corporation (BMC)", "dept": "Roads and Traffic Department", "portal": "https://portal.mcgm.gov.in"},
            "Bengaluru": {"authority": "Bruhat Bengaluru Mahanagara Palike (BBMP)", "dept": "Road Infrastructure Division", "portal": "https://bbmp.gov.in"},
            "Pune": {"authority": "Pune Municipal Corporation (PMC)", "dept": "Road Dept & Maintenance", "portal": "https://pmc.gov.in"},
            "Hyderabad": {"authority": "Greater Hyderabad Municipal Corporation (GHMC)", "dept": "Town Planning & Roads Division", "portal": "https://ghmc.gov.in"},
            "Chennai": {"authority": "Greater Chennai Corporation (GCC)", "dept": "Bus Route Roads & Special Projects", "portal": "https://chennaicorporation.gov.in"},
            "Kolkata": {"authority": "Kolkata Municipal Corporation (KMC)", "dept": "Roads Division", "portal": "https://www.kmcgov.in"},
            "Default": {"authority": "Local Municipal Corporation / Public Works Department (PWD)", "dept": "Civil Works & Road Engineering", "portal": "https://cpgrams.nic.in"}
        }
    },
    "garbage": {
        "name": "Solid Waste & Garbage Overflow",
        "name_hi": "कचरा एवं ठोस अपशिष्ट प्रबंधन",
        "keywords": [
            "garbage", "trash", "waste", "dump", "dustbin", "litter", "foul smell", "stink",
            "plastic", "overflowing bin", "debris", "malba", "kachra", "koora", "kooda", "badbu",
            "door to door collection", "sweeper", "safai", "kachrewala", "solid waste",
            "कचरा", "कूड़ा", "गंदगी", "बदबू", "सफाई", "डस्टबिन"
        ],
        "default_sla_hours": 24,
        "urgency_triggers": ["near school", "hospital", "dead animal", "disease", "toxic", "burning", "fire", "foul smell", "dengue"],
        "department_code": "SOLID_WASTE",
        "authority_templates": {
            "Delhi": {"authority": "Municipal Corporation of Delhi (MCD)", "dept": "Department of Environment Management Services (DEMS)", "portal": "https://swachhbharatmission.ddws.gov.in"},
            "Mumbai": {"authority": "Brihanmumbai Municipal Corporation (BMC)", "dept": "Solid Waste Management (SWM) Dept", "portal": "https://swachhbharatmission.ddws.gov.in"},
            "Bengaluru": {"authority": "Bruhat Bengaluru Mahanagara Palike (BBMP)", "dept": "Solid Waste Management Cell", "portal": "https://bbmp.gov.in"},
            "Pune": {"authority": "Pune Municipal Corporation (PMC)", "dept": "Solid Waste Management Dept", "portal": "https://pmc.gov.in"},
            "Hyderabad": {"authority": "Greater Hyderabad Municipal Corporation (GHMC)", "dept": "Health and Sanitation Wing", "portal": "https://ghmc.gov.in"},
            "Chennai": {"authority": "Greater Chennai Corporation (GCC)", "dept": "Solid Waste Management Department", "portal": "https://chennaicorporation.gov.in"},
            "Kolkata": {"authority": "Kolkata Municipal Corporation (KMC)", "dept": "Solid Waste Management Wing", "portal": "https://www.kmcgov.in"},
            "Default": {"authority": "City Municipal Health & Sanitation Department", "dept": "Solid Waste Management Wing", "portal": "https://swachhbharat.mygov.in"}
        }
    },
    "streetlights": {
        "name": "Streetlights & Electrical Hazards",
        "name_hi": "स्ट्रीट लाइट एवं बिजली के खतरे",
        "keywords": [
            "streetlight", "street light", "light pole", "dark street", "no light", "broken bulb",
            "lamp post", "hanging wire", "open wire", "live wire", "sparking", "transformer",
            "electric pole", "bijli", "batti", "khamba", "andhera", "wire khula", "spark",
            "स्ट्रीट लाइट", "बिजली", "अंधेरा", "तार खुला", "खंभा", "बत्ती"
        ],
        "default_sla_hours": 24,
        "urgency_triggers": ["live wire", "sparking", "hanging wire", "high voltage", "water nearby", "shock", "current", "accident", "women safety"],
        "department_code": "ELECTRICAL_STREETLIGHT",
        "authority_templates": {
            "Delhi": {"authority": "MCD Electrical Dept / BSES / Tata Power DDL", "dept": "Street Lighting & Electrical Division", "portal": "https://mcdonline.nic.in"},
            "Mumbai": {"authority": "BMC Electrical Dept / Adani Electricity / BEST", "dept": "Mechanical & Electrical Department", "portal": "https://portal.mcgm.gov.in"},
            "Bengaluru": {"authority": "Bangalore Electricity Supply Company (BESCOM) / BBMP", "dept": "Electrical Infrastructure Cell", "portal": "https://bescom.karnataka.gov.in"},
            "Pune": {"authority": "Pune Municipal Corporation (PMC) / MSEDCL", "dept": "Electrical Dept", "portal": "https://pmc.gov.in"},
            "Hyderabad": {"authority": "TSSPDCL / GHMC Electrical Wing", "dept": "Street Lighting Cell", "portal": "https://ghmc.gov.in"},
            "Chennai": {"authority": "Greater Chennai Corporation (GCC) / TANGEDCO", "dept": "Electrical Department", "portal": "https://chennaicorporation.gov.in"},
            "Kolkata": {"authority": "CESC / Kolkata Municipal Corporation (KMC)", "dept": "Lighting Department", "portal": "https://www.kmcgov.in"},
            "Default": {"authority": "State Electricity Distribution Company (DISCOM) / Municipal Electrical Cell", "dept": "Street Lighting and Distribution", "portal": "https://cpgrams.nic.in"}
        }
    },
    "water_supply": {
        "name": "Water Supply & Pipeline Leakage",
        "name_hi": "जल आपूर्ति एवं पाइपलाइन रिसाव",
        "keywords": [
            "water", "pipe", "pipeline", "leak", "leakage", "dirty water", "contaminated water",
            "no water", "low pressure", "water tanker", "burst pipe", "drinking water",
            "paani", "pani", "paani nahi aa raha", "ganda paani", "pipe phat gaya", "nal", "water supply",
            "पानी", "जल आपूर्ति", "गंदा पानी", "पाइप लीकेज", "नल", "पानी नहीं आ रहा"
        ],
        "default_sla_hours": 36,
        "urgency_triggers": ["contaminated", "foul smell", "yellow water", "black water", "hospital", "burst pipe", "flooding", "days without water", "typhoid", "cholera"],
        "department_code": "WATER_BOARD",
        "authority_templates": {
            "Delhi": {"authority": "Delhi Jal Board (DJB)", "dept": "Water Supply & Distribution Network", "portal": "http://delhijalboard.nic.in"},
            "Mumbai": {"authority": "Brihanmumbai Municipal Corporation (BMC)", "dept": "Hydraulic Engineer's Department", "portal": "https://portal.mcgm.gov.in"},
            "Bengaluru": {"authority": "Bangalore Water Supply and Sewerage Board (BWSSB)", "dept": "Water Distribution Division", "portal": "https://bwssb.karnataka.gov.in"},
            "Pune": {"authority": "Pune Municipal Corporation (PMC)", "dept": "Water Supply Department", "portal": "https://pmc.gov.in"},
            "Hyderabad": {"authority": "Hyderabad Metropolitan Water Supply and Sewerage Board (HMWSSB)", "dept": "Operations & Maintenance", "portal": "https://www.hyderabadwater.gov.in"},
            "Chennai": {"authority": "Chennai MetroWater (CMWSSB)", "dept": "Area Operations & Distribution", "portal": "https://chennaimetrowater.tn.gov.in"},
            "Kolkata": {"authority": "Kolkata Municipal Corporation (KMC)", "dept": "Water Supply Department", "portal": "https://www.kmcgov.in"},
            "Default": {"authority": "State / Municipal Water Supply & Sewerage Board", "dept": "Drinking Water Distribution Wing", "portal": "https://cpgrams.nic.in"}
        }
    },
    "drainage": {
        "name": "Drainage & Sewerage Overflow",
        "name_hi": "जल निकासी एवं सीवर ओवरफ्लो",
        "keywords": [
            "drain", "drainage", "sewer", "sewage", "manhole", "open manhole", "gutter",
            "waterlogging", "flooding", "blocked drain", "clogged", "monsoon water",
            "naala", "nala", "naali", "nali", "gutter ubal raha hai", "manhole khula", "jal jamav",
            "ड्रेनेज", "नाली", "नाला", "सीवर", "मैनहोल", "जल भराव", "गंदा पानी"
        ],
        "default_sla_hours": 24,
        "urgency_triggers": ["open manhole", "child fell", "accident risk", "house flooded", "overflowing in street", "foul smell", "stagnant water"],
        "department_code": "DRAINAGE_SEWERAGE",
        "authority_templates": {
            "Delhi": {"authority": "Municipal Corporation of Delhi (MCD) / Delhi Jal Board (DJB)", "dept": "Storm Water Drains & Sewerage Dept", "portal": "https://mcdonline.nic.in"},
            "Mumbai": {"authority": "Brihanmumbai Municipal Corporation (BMC)", "dept": "Storm Water Drains (SWD) Department", "portal": "https://portal.mcgm.gov.in"},
            "Bengaluru": {"authority": "BWSSB & BBMP Storm Water Drain Division", "dept": "Drainage & Sewer Maintenance", "portal": "https://bwssb.karnataka.gov.in"},
            "Pune": {"authority": "Pune Municipal Corporation (PMC)", "dept": "Drainage Department", "portal": "https://pmc.gov.in"},
            "Hyderabad": {"authority": "GHMC & HMWSSB", "dept": "Storm Water Drainage Wing", "portal": "https://ghmc.gov.in"},
            "Chennai": {"authority": "Greater Chennai Corporation (GCC) & CMWSSB", "dept": "Storm Water Drains & Sewerage", "portal": "https://chennaicorporation.gov.in"},
            "Kolkata": {"authority": "Kolkata Municipal Corporation (KMC)", "dept": "Drainage & Sewerage Department", "portal": "https://www.kmcgov.in"},
            "Default": {"authority": "Municipal Drainage & Sewerage Board", "dept": "Public Health Engineering Department (PHED)", "portal": "https://cpgrams.nic.in"}
        }
    },
    "traffic_signals": {
        "name": "Traffic Signals & Road Safety",
        "name_hi": "ट्रैफिक सिग्नल एवं सड़क सुरक्षा",
        "keywords": [
            "traffic light", "traffic signal", "signal broken", "blinking light", "zebra crossing",
            "speed breaker", "signboard", "traffic jam", "no police", "batti band",
            "ट्रैफिक", "सिग्नल खराब", "रेड लाइट", "स्पीड ब्रेकर"
        ],
        "default_sla_hours": 12,
        "urgency_triggers": ["junction", "high speed", "accident zone", "blind spot", "school crossing"],
        "department_code": "TRAFFIC_POLICE",
        "authority_templates": {
            "Delhi": {"authority": "Delhi Traffic Police / MCD Road Safety Cell", "dept": "Traffic Engineering & Management Branch", "portal": "https://delhitrafficpolice.nic.in"},
            "Mumbai": {"authority": "Mumbai Traffic Police / BMC Traffic Division", "dept": "Traffic Control Branch", "portal": "https://trafficpolicemumbai.maharashtra.gov.in"},
            "Bengaluru": {"authority": "Bengaluru Traffic Police (BTP)", "dept": "Traffic Management Centre", "portal": "https://btp.gov.in"},
            "Pune": {"authority": "Pune Traffic Police", "dept": "Traffic Planning & Signal Maintenance", "portal": "https://punepolice.gov.in"},
            "Hyderabad": {"authority": "Hyderabad Traffic Police", "dept": "Traffic Signaling Wing", "portal": "https://trafficpolice.telangana.gov.in"},
            "Chennai": {"authority": "Chennai City Traffic Police (CCTP)", "dept": "Traffic Engineering Wing", "portal": "https://chennaicitypolice.tn.gov.in"},
            "Kolkata": {"authority": "Kolkata Traffic Police", "dept": "Signal and Traffic Planning Section", "portal": "https://kolkatatrafficpolice.gov.in"},
            "Default": {"authority": "City Traffic Police & Municipal Traffic Wing", "dept": "Traffic Engineering Department", "portal": "https://cpgrams.nic.in"}
        }
    },
    "encroachment": {
        "name": "Illegal Encroachment & Unauthorized Construction",
        "name_hi": "अवैध अतिक्रमण एवं अनधिकृत निर्माण",
        "keywords": [
            "encroachment", "illegal shop", "hawker blocking", "illegal construction", "footpath blocked",
            "kabza", "illegal parking", "building violation", "pathway blocked", "illegal banner",
            "अतिक्रमण", "अवैध निर्माण", "कब्जा", "फुटपाथ जाम", "दुकानदार"
        ],
        "default_sla_hours": 72,
        "urgency_triggers": ["public danger", "emergency vehicle blocked", "ambulance cannot enter", "school gate"],
        "department_code": "TOWN_PLANNING",
        "authority_templates": {
            "Delhi": {"authority": "Municipal Corporation of Delhi (MCD) / DDA", "dept": "Building & Enforcement Department", "portal": "https://mcdonline.nic.in"},
            "Mumbai": {"authority": "Brihanmumbai Municipal Corporation (BMC)", "dept": "Encroachment Removal Cell & Building Proposal Dept", "portal": "https://portal.mcgm.gov.in"},
            "Bengaluru": {"authority": "Bruhat Bengaluru Mahanagara Palike (BBMP)", "dept": "Town Planning and Encroachment Wing", "portal": "https://bbmp.gov.in"},
            "Pune": {"authority": "Pune Municipal Corporation (PMC)", "dept": "Encroachment Removal Department", "portal": "https://pmc.gov.in"},
            "Hyderabad": {"authority": "Greater Hyderabad Municipal Corporation (GHMC)", "dept": "Enforcement, Vigilance & Disaster Management (EV&DM)", "portal": "https://ghmc.gov.in"},
            "Chennai": {"authority": "Greater Chennai Corporation (GCC)", "dept": "Town Planning and Enforcement", "portal": "https://chennaicorporation.gov.in"},
            "Kolkata": {"authority": "Kolkata Municipal Corporation (KMC)", "dept": "Building & Market Department", "portal": "https://www.kmcgov.in"},
            "Default": {"authority": "Municipal Enforcement & Town Planning Authority", "dept": "Anti-Encroachment Cell", "portal": "https://cpgrams.nic.in"}
        }
    },
    "pollution_environment": {
        "name": "Pollution & Environmental Hazards",
        "name_hi": "प्रदूषण एवं पर्यावरणीय खतरे",
        "keywords": [
            "smoke", "pollution", "air pollution", "burning plastic", "chemical smell", "dust",
            "noise", "loudspeaker", "tree fallen", "tree trimming", "lake pollution", "river waste",
            "pradushan", "dhuwan", "dhooa", "patakhe", "shor", "ped gir gaya",
            "प्रदूषण", "धुआं", "शोर", "पेड़ गिर गया", "रासायनिक कचरा"
        ],
        "default_sla_hours": 36,
        "urgency_triggers": ["breathing issue", "toxic chemical", "asthma", "tree collapsed on house", "fire risk"],
        "department_code": "ENVIRONMENT_POLLUTION",
        "authority_templates": {
            "Delhi": {"authority": "Delhi Pollution Control Committee (DPCC) / MCD Horticulture", "dept": "Air Quality Management & Tree Authority", "portal": "https://dpcc.delhigovt.nic.in"},
            "Mumbai": {"authority": "Maharashtra Pollution Control Board (MPCB) / BMC Tree Authority", "dept": "Environment & Garden Department", "portal": "https://mpcb.gov.in"},
            "Bengaluru": {"authority": "Karnataka State Pollution Control Board (KSPCB) / BBMP Forest Cell", "dept": "Forest & Environment Division", "portal": "https://kspcb.karnataka.gov.in"},
            "Pune": {"authority": "PMC Tree Authority / MPCB", "dept": "Garden and Environment Department", "portal": "https://pmc.gov.in"},
            "Hyderabad": {"authority": "Telangana State Pollution Control Board (TSPCB) / GHMC Urban Biodiversity", "dept": "Urban Biodiversity Wing", "portal": "https://tspcb.capp.telangana.gov.in"},
            "Chennai": {"authority": "Tamil Nadu Pollution Control Board (TNPCB) / GCC Parks Dept", "dept": "Parks and Playfields Department", "portal": "https://tnpcb.gov.in"},
            "Kolkata": {"authority": "West Bengal Pollution Control Board (WBPCB) / KMC Parks", "dept": "Parks and Squares Department", "portal": "https://www.wbpcb.gov.in"},
            "Default": {"authority": "State Pollution Control Board / Municipal Horticulture Dept", "dept": "Environment and Sanitation Wing", "portal": "https://cpgrams.nic.in"}
        }
    }
}

class RoutingEngine:
    """
    Intelligent AI/NLP civic grievance routing engine that understands plain-language complaints,
    maps them to official government authorities, determines urgency, and drafts structured petitions.
    """

    @classmethod
    def analyze(cls, text: str, city: Optional[str] = "Delhi", address: Optional[str] = None, lat: Optional[float] = None, lng: Optional[float] = None, language: str = "en") -> Dict[str, Any]:
        text_lower = text.lower().strip()
        matched_category = "potholes"
        highest_score = 0
        
        # 1. Match category using keyword scoring
        for cat_key, cat_data in CIVIC_TAXONOMY.items():
            score = 0
            for kw in cat_data["keywords"]:
                if kw in text_lower:
                    score += 2 if len(kw.split()) > 1 else 1
            if score > highest_score:
                highest_score = score
                matched_category = cat_key
        
        cat_info = CIVIC_TAXONOMY.get(matched_category, CIVIC_TAXONOMY["potholes"])
        confidence = min(0.98, max(0.72, 0.70 + (highest_score * 0.08)))
        
        # 2. Determine Urgency
        urgency = "Medium"
        urgency_reasons = []
        for trigger in cat_info["urgency_triggers"]:
            if trigger in text_lower:
                urgency = "High"
                urgency_reasons.append(trigger)
        
        if any(w in text_lower for w in ["emergency", "critical", "live wire", "death", "child fell", "urgent", "danger to life", "current", "open manhole"]):
            urgency = "Critical"
            urgency_reasons.append("immediate safety risk")
        elif highest_score <= 1 and urgency == "Medium":
            urgency = "Low"

        # 3. Locate Authority for City
        city_key = "Default"
        if city:
            for known_city in ["Delhi", "Mumbai", "Bengaluru", "Pune", "Hyderabad", "Chennai", "Kolkata"]:
                if known_city.lower() in city.lower():
                    city_key = known_city
                    break
        
        authority_info = cat_info["authority_templates"].get(city_key, cat_info["authority_templates"]["Default"])
        sla_hours = cat_info["default_sla_hours"]
        if urgency == "Critical":
            sla_hours = max(6, sla_hours // 3)
        elif urgency == "High":
            sla_hours = max(12, int(sla_hours * 0.6))

        # 4. Generate Structured Formal Complaint
        location_str = address if address else f"{city} Municipality Area"
        structured_title = cls._generate_formal_title(cat_info["name"], location_str, urgency)
        structured_complaint = cls._generate_formal_petition(
            citizen_input=text,
            category_name=cat_info["name"],
            authority=authority_info["authority"],
            department=authority_info["dept"],
            location=location_str,
            urgency=urgency,
            sla_hours=sla_hours
        )

        key_points = [
            f"Category identified: {cat_info['name']}",
            f"Urgency assessment: {urgency} (SLA turnaround: {sla_hours} hours)",
            f"Jurisdiction mapped to: {authority_info['authority']}",
            f"Field Division: {authority_info['dept']}"
        ]

        recommended_actions = [
            "Review and verify the drafted complaint petition below.",
            "Confirm or adjust your pinpoint GPS location on the map.",
            "Attach clear photo evidence if available to expedite inspection.",
            "Submit directly or copy tracking reference for city municipal portal."
        ]

        suggested_channels = [
            {
                "channel_name": "All Problem One Solution Direct",
                "type": "In-App Integrated",
                "badge": "Recommended (Tracked)",
                "description": "Directly logged in municipal grievance tracking system with instant reference ID."
            },
            {
                "channel_name": f"{authority_info['authority']} Official Portal",
                "type": "Web Portal",
                "badge": "Official Website",
                "url": authority_info.get("portal", "https://cpgrams.nic.in")
            },
            {
                "channel_name": "CPGRAMS (Central Government Portal)",
                "type": "National Grievance Escalation",
                "badge": "National Portal",
                "url": "https://pgportal.gov.in"
            }
        ]

        if matched_category == "garbage":
            suggested_channels.append({
                "channel_name": "Swachhata-MoHUA App",
                "type": "Ministry of Housing & Urban Affairs",
                "badge": "Swachh Bharat Official",
                "url": "https://swachhbharatmission.ddws.gov.in"
            })

        return {
            "category": matched_category,
            "category_display": cat_info["name"],
            "urgency": urgency,
            "confidence_score": round(confidence, 2),
            "responsible_authority": authority_info["authority"],
            "responsible_department": authority_info["dept"],
            "jurisdiction_note": f"Responsible civic authority for {cat_info['name']} in {city_key if city_key != 'Default' else city}",
            "sla_hours": sla_hours,
            "official_portal_url": authority_info.get("portal"),
            "structured_title": structured_title,
            "structured_complaint": structured_complaint,
            "key_points": key_points,
            "recommended_actions": recommended_actions,
            "suggested_channels": suggested_channels
        }

    @staticmethod
    def _generate_formal_title(category_name: str, location: str, urgency: str) -> str:
        prefix = "[URGENT] " if urgency in ["High", "Critical"] else ""
        return f"{prefix}Grievance regarding {category_name} at {location}"

    @staticmethod
    def _generate_formal_petition(citizen_input: str, category_name: str, authority: str, department: str, location: str, urgency: str, sla_hours: int) -> str:
        return (
            f"To,\n"
            f"The Competent Authority / Executive Engineer,\n"
            f"{department},\n"
            f"{authority}.\n\n"
            f"Subject: Formal Civic Grievance regarding {category_name} at {location}\n\n"
            f"Respected Sir/Madam,\n\n"
            f"I am writing as a responsible citizen to bring to your immediate attention a pressing civic issue in our locality. "
            f"The details of the concern reported by the residents are summarized as follows:\n\n"
            f"\" {citizen_input} \"\n\n"
            f"• Location / Area: {location}\n"
            f"• Classification: {category_name}\n"
            f"• Priority / Urgency Level: {urgency}\n"
            f"• Expected Citizen Charter SLA Resolution Time: Within {sla_hours} hours\n\n"
            f"This condition causes significant inconvenience and poses potential safety and health risks to daily commuters, local residents, and children. "
            f"We kindly request an on-site inspection by your field team and prompt remedial action at the earliest.\n\n"
            f"Thank you for your prompt dedication to public service and community welfare.\n\n"
            f"Yours sincerely,\n"
            f"Concerned Citizen (via All Problem One Solution)"
        )

# All Problem One Solution (APOS)
> **"One simple app to help citizens report problems to the right government department."**  
> *"Tell us the problem. We help you find the right place to report it."*

---

## 🌟 Overview & Product Vision

In India, citizens face common civic challenges daily—such as potholes, overflowing garbage dumps, malfunctioning streetlights, contaminated or broken water pipelines, and blocked sewage drainage.

**The Core Problem:**
- **Which department is responsible?** (Is a road under the Municipal Corporation, PWD, NHAI, or Cantonment Board?)
- **Where should the complaint be submitted?** (Separate state portals, national CPGRAMS, municipal apps, or physical ward offices?)
- **How can the complaint be tracked?** (Lack of transparent reference numbers and SLA resolution milestones.)

**The Solution — All Problem One Solution:**
- Citizens describe their concern in **simple, everyday language** (English, Hindi, Marathi, etc.) or voice input.
- **AI-assisted problem classification** instantly understands the issue, estimates urgency, and computes Citizen Charter SLA.
- **Verified Department Routing** identifies the exact responsible authority (e.g. MCD/PWD in Delhi, BMC in Mumbai, BBMP in Bengaluru, PMC in Pune, DJB/BWSSB for water, etc.).
- Auto-drafts a formal, structured grievance petition.
- Provides citizen-controlled review before final submission.
- Keeps all complaint information and live tracking milestones in one unified dashboard with reference ID format `APOS-2026-XXXXX`.

---

## 🚀 Key Features

| Feature | Description |
|---|---|
| **Simple Problem Reporting** | Plain text or voice dictation in English, Hindi, and regional languages. |
| **AI Problem Classification** | Multi-keyword and NLP taxonomy classification across all 5 MVP civic domains. |
| **Verified Authority Routing** | Pre-mapped database of verified municipal and state departments across major Indian metros + National CPGRAMS fallback. |
| **Citizen-Charter SLA Calculation** | Calculates resolution target times (e.g. 24h for garbage/lights, 48h for potholes, emergency 6h for burst water mains). |
| **Complaint Drafting** | Auto-generates formal petitions with subject line, jurisdiction info, and citizen voice. |
| **Location & GPS Pinpoint** | Interactive Leaflet maps + one-click GPS detection + ward & landmark tagging. |
| **Official PDF Export** | Download a formal, printable grievance report with QR/tracking code for physical ward submission or RTI follow-up. |
| **Reference Tracking & Timeline** | Live status progression: *Submitted ➔ Acknowledged ➔ In Progress ➔ Resolved* with officer notes. |
| **Community Feed & Upvotes** | Local citizens can upvote nearby issues ("Me Too") to highlight critical hotspots and avoid duplicate tickets. |
| **Department Officer Portal** | Officers can update status, assign engineers, upload resolution photos, and inspect civic analytics. |

---

## 🛠️ Technology Stack

- **Backend**: Python 3.10+, FastAPI, Uvicorn
- **Database & ORM**: Microsoft SQL Server (SQLAlchemy ORM + pyodbc)
- **Routing Engine**: NLP rule & semantic taxonomy engine with verified civic directory
- **PDF Generation**: ReportLab PDF library
- **Frontend**: Responsive Single-Page Application (HTML5, Tailwind CSS, Lucide Icons, Leaflet Maps)
- **Internationalization**: Multi-language support (English, Hindi, Marathi)

---

## ⚡ Quick Start

### 1. Install Dependencies
```bash
pip install fastapi uvicorn sqlalchemy pydantic jinja2 python-multipart reportlab pyodbc
```

### 2. Run the Application
From the project root:
```bash
python run.py
```
Or with uvicorn:
```bash
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

### 3. Open in Browser
- **Citizen Portal & Web App**: [http://127.0.0.1:8000](http://127.0.0.1:8000)
- **Interactive OpenAPI Docs (Swagger)**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **Alternative ReDoc Docs**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

## 🧪 Running Unit Tests

Run the automated test suite covering classification, routing, REST endpoints, and PDF generation:
```bash
python -m unittest discover -s tests
```

---

## 📋 MVP Scope & Pilot Areas

As specified in the product specification, the initial release pilots with the 5 most critical civic issues:
1. **Garbage & Solid Waste Management** (Overflowing bins, collection delays, waste burning)
2. **Potholes & Road Damage** (Cratered roads, broken footpaths, accident hazards)
3. **Streetlights & Electrical** (Dark road stretches, broken poles, hanging live wires)
4. **Water Supply & Leakages** (Low pressure, dirty water, burst main pipelines)
5. **Drainage & Sewage** (Blocked gullies, open manholes, monsoon overflow)
# All_problem_one_solution
# All-problem-one-solution
# All-problem-one-solution
# All-problem-one-solution
# All-problem-one-solution
# All-problem-one-solution
# All-problem-one-solution

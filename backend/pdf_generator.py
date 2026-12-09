import io
import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable

def generate_grievance_pdf(grievance_dict: dict) -> bytes:
    """
    Generates a formal All Problem One Solution official grievance report PDF.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#1e3a8a"),
        alignment=1 # Center
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#4b5563"),
        alignment=1
    )

    header_ref_style = ParagraphStyle(
        'HeaderRef',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#b91c1c")
    )

    section_heading_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#1e3a8a")
    )

    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#1f2937")
    )

    elements = []

    # 1. Header Banner
    elements.append(Paragraph("ALL PROBLEM ONE SOLUTION", title_style))
    elements.append(Paragraph("Unified Civic Grievance Redressal & Department Routing Portal", subtitle_style))
    elements.append(Paragraph("<i>One Simple App To Help Citizens Report Problems To The Right Department</i>", subtitle_style))
    elements.append(Spacer(1, 10))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#1e3a8a"), spaceAfter=15))

    # 2. Reference & Metadata Table
    ref_id = grievance_dict.get("reference_id", "APOS-2026-UNKNOWN")
    created_at = grievance_dict.get("created_at")
    date_str = created_at.strftime("%d %B %Y, %I:%M %p") if isinstance(created_at, datetime.datetime) else str(created_at)
    
    status = grievance_dict.get("status", "Submitted")
    urgency = grievance_dict.get("urgency", "Medium")

    meta_data = [
        [
            Paragraph(f"<b>Grievance ID:</b> <font color='#b91c1c'>{ref_id}</font>", body_style),
            Paragraph(f"<b>Date of Filing:</b> {date_str}", body_style)
        ],
        [
            Paragraph(f"<b>Current Status:</b> <b>{status}</b>", body_style),
            Paragraph(f"<b>Urgency / Priority:</b> <b>{urgency}</b>", body_style)
        ],
        [
            Paragraph(f"<b>Responsible Authority:</b> {grievance_dict.get('responsible_authority', 'Municipal Corp')}", body_style),
            Paragraph(f"<b>Department:</b> {grievance_dict.get('responsible_department', 'Civil Works')}", body_style)
        ]
    ]

    t_meta = Table(meta_data, colWidths=[260, 260])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8fafc")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    elements.append(t_meta)
    elements.append(Spacer(1, 15))

    # 3. Complainant & Location Details
    elements.append(Paragraph("1. Citizen & Location Information", section_heading_style))
    elements.append(Spacer(1, 4))
    
    ward_val = grievance_dict.get("ward")
    ward_suffix = f" (Ward {ward_val})" if ward_val else ""
    city_display = f"{grievance_dict.get('city', '')}{ward_suffix}"

    landmark_val = grievance_dict.get("landmark")
    landmark_suffix = f" (Near {landmark_val})" if landmark_val else ""
    address_display = f"{grievance_dict.get('address', 'N/A')}{landmark_suffix}"

    citizen_info = [
        [
            Paragraph("<b>Complainant Name:</b>", body_style),
            Paragraph(grievance_dict.get("citizen_name", "N/A"), body_style),
            Paragraph("<b>Contact Phone:</b>", body_style),
            Paragraph(grievance_dict.get("citizen_phone", "N/A"), body_style)
        ],
        [
            Paragraph("<b>City / Ward:</b>", body_style),
            Paragraph(city_display, body_style),
            Paragraph("<b>PIN Code:</b>", body_style),
            Paragraph(grievance_dict.get("pincode", "N/A") or "N/A", body_style)
        ],
        [
            Paragraph("<b>Full Location / Address:</b>", body_style),
            Paragraph(address_display, body_style),
            Paragraph("<b>GPS Coordinates:</b>", body_style),
            Paragraph(f"{grievance_dict.get('latitude', 'N/A')}, {grievance_dict.get('longitude', 'N/A')}", body_style)
        ]
    ]
    t_citizen = Table(citizen_info, colWidths=[130, 140, 120, 130])
    t_citizen.setStyle(TableStyle([
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#f1f5f9")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    elements.append(t_citizen)
    elements.append(Spacer(1, 15))

    # 4. Formal Petition Text
    elements.append(Paragraph("2. Official Grievance Petition", section_heading_style))
    elements.append(Spacer(1, 4))
    
    title_p = Paragraph(f"<b>Subject: {grievance_dict.get('structured_title', 'Civic Complaint')}</b>", body_style)
    elements.append(title_p)
    elements.append(Spacer(1, 6))

    complaint_lines = grievance_dict.get("structured_complaint", "").split("\n")
    for line in complaint_lines:
        if line.strip():
            elements.append(Paragraph(line.replace("\"", "&quot;"), body_style))
            elements.append(Spacer(1, 3))
        else:
            elements.append(Spacer(1, 4))

    elements.append(Spacer(1, 15))

    # 5. Tracking & Legal Notice
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cbd5e1"), spaceAfter=8))
    notice_text = (
        "<b>Verification & Redressal Notice:</b> This grievance has been officially cataloged under the All Problem One Solution "
        "framework in compliance with the Public Services Guarantee / Citizen Charter. The responsible authority is requested "
        "to acknowledge receipt and initiate field resolution within prescribed SLA timelines. For online verification, visit "
        "the All Problem One Solution Portal and enter Reference ID: <b>" + ref_id + "</b>."
    )
    elements.append(Paragraph(notice_text, subtitle_style))

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()

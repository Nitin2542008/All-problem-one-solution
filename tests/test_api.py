import os
import sys
import unittest

# Ensure citizen_connect is in python path
current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from fastapi.testclient import TestClient
from backend.main import app
from backend.routing_engine import RoutingEngine
from backend.pdf_generator import generate_grievance_pdf

client = TestClient(app)

class TestAllProblemOneSolution(unittest.TestCase):

    def test_01_routing_engine_pothole(self):
        """Test AI routing for pothole complaint"""
        result = RoutingEngine.analyze(
            text="Huge pothole right in front of DAV school gate, bike riders slipping.",
            city="Delhi"
        )
        self.assertEqual(result["category"], "potholes")
        self.assertIn("MCD", result["responsible_authority"])
        self.assertEqual(result["urgency"], "High")
        self.assertTrue(len(result["structured_complaint"]) > 50)

    def test_02_routing_engine_garbage_hindi(self):
        """Test AI routing for garbage problem in Hindi"""
        result = RoutingEngine.analyze(
            text="हमारे इलाके में 4 दिन से कचरा नहीं उठा है, बहुत बदबू आ रही है",
            city="Mumbai"
        )
        self.assertEqual(result["category"], "garbage")
        self.assertIn("BMC", result["responsible_authority"])
        self.assertIn("Solid Waste", result["responsible_department"])

    def test_03_routing_engine_water_supply(self):
        """Test AI routing for burst drinking water pipeline"""
        result = RoutingEngine.analyze(
            text="Main drinking water pipeline has burst on 100 Feet Road",
            city="Bengaluru"
        )
        self.assertEqual(result["category"], "water_supply")
        self.assertIn("BWSSB", result["responsible_authority"])

    def test_04_create_and_track_grievance(self):
        """Test creating a new grievance via REST API and tracking it"""
        payload = {
            "citizen_name": "Test Citizen",
            "citizen_phone": "+91 99999 11111",
            "citizen_email": "test@citizen.in",
            "original_text": "Broken streetlight near bus stop making area pitch dark at night.",
            "language": "en",
            "category": "streetlights",
            "urgency": "High",
            "confidence_score": 0.95,
            "responsible_authority": "MCD Electrical Dept",
            "responsible_department": "Street Lighting Cell",
            "submission_channel": "All Problem One Solution Direct",
            "structured_title": "[URGENT] Broken Streetlight at Bus Stop",
            "structured_complaint": "To Executive Engineer, Kindly fix the dark street light near bus stop.",
            "city": "Delhi",
            "ward": "Ward 12",
            "pincode": "110001",
            "address": "Connaught Place Block A",
            "landmark": "Near Bus Stop",
            "latitude": 28.6328,
            "longitude": 77.2197
        }

        res = client.post("/api/grievances", json=payload)
        self.assertEqual(res.status_code, 200)
        data = res.json()
        ref_id = data["reference_id"]
        self.assertTrue(ref_id.startswith("APOS-2026-"))
        self.assertEqual(data["status"], "Submitted")
        self.assertTrue(len(data["timeline_events"]) >= 1)

        # Track grievance
        res_track = client.get(f"/api/grievances/{ref_id}")
        self.assertEqual(res_track.status_code, 200)
        track_data = res_track.json()
        self.assertEqual(track_data["reference_id"], ref_id)

        # Upvote grievance
        res_upvote = client.post(f"/api/grievances/{ref_id}/upvote", json={"citizen_identifier": "unit_test_user_1"})
        self.assertEqual(res_upvote.status_code, 200)
        self.assertTrue(res_upvote.json()["success"])

        # Update status by officer
        update_payload = {
            "status": "In Progress",
            "assigned_officer": "Er. Anil Kumar",
            "officer_contact": "011-23220000",
            "status_note": "Inspection team on site with repair ladder vehicle."
        }
        res_update = client.patch(f"/api/grievances/{ref_id}/status", json=update_payload)
        self.assertEqual(res_update.status_code, 200)
        updated_data = res_update.json()
        self.assertEqual(updated_data["status"], "In Progress")
        self.assertEqual(updated_data["assigned_officer"], "Er. Anil Kumar")

    def test_05_generate_pdf(self):
        """Test PDF petition generator"""
        sample_dict = {
            "reference_id": "APOS-2026-99999",
            "created_at": "2026-08-23",
            "status": "In Progress",
            "urgency": "High",
            "citizen_name": "Ravi Verma",
            "citizen_phone": "+91 98765 00000",
            "city": "Delhi",
            "ward": "Ward 5",
            "pincode": "110001",
            "address": "Barakhamba Road",
            "landmark": "Near Metro",
            "latitude": 28.63,
            "longitude": 77.22,
            "responsible_authority": "Municipal Corporation of Delhi",
            "responsible_department": "Road Engineering Wing",
            "structured_title": "Urgent Pothole Repair",
            "structured_complaint": "To Executive Engineer, Pothole repair required."
        }
        pdf_bytes = generate_grievance_pdf(sample_dict)
        self.assertTrue(len(pdf_bytes) > 500)
        self.assertTrue(pdf_bytes.startswith(b"%PDF"))

    def test_06_civic_stats_api(self):
        """Test civic stats and analytics endpoint"""
        res = client.get("/api/stats")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("total_grievances", data)
        self.assertIn("resolved_grievances", data)
        self.assertIn("resolution_rate", data)

if __name__ == "__main__":
    unittest.main()

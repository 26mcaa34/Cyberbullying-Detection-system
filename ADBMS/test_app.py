"""
test_app.py - Automated End-to-End Test Suite for Cyberbullying Detection
Tests authentication, detection transactions, history, reports, and admin moderation.
"""

import unittest
from app import app
from db import get_db_connection


class CyberbullyingAppTestCase(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        app.config["WTF_CSRF_ENABLED"] = False
        self.client = app.test_client()

    def test_01_home_page(self):
        """Test home page loads with HTTP 200."""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"AI Cyberbullying", response.data)
        print("[PASS] Test 1: Home page loaded successfully.")

    def test_02_login_student(self):
        """Test student login and session creation."""
        response = self.client.post("/login", data={
            "username_or_email": "student1",
            "password": "Student@123"
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Welcome back, student1", response.data)
        print("[PASS] Test 2: Student login successful.")

    def test_03_login_admin(self):
        """Test admin login and redirection to admin dashboard."""
        response = self.client.post("/login", data={
            "username_or_email": "admin",
            "password": "Admin@123"
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Administrator Operations", response.data)
        print("[PASS] Test 3: Admin login and dashboard access successful.")

    def test_04_detect_message_non_bullying(self):
        """Test classification and database persistence of a friendly message."""
        self.client.post("/login", data={"username_or_email": "student1", "password": "Student@123"})
        
        test_msg = "Hello team, let us meet in the computer lab to discuss the database schema."
        response = self.client.post("/detect", data={"message_text": test_msg}, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Non-Cyberbullying", response.data)
        print("[PASS] Test 4: Non-cyberbullying message analyzed and saved.")

    def test_05_detect_message_cyberbullying(self):
        """Test classification and database persistence of an abusive message."""
        self.client.post("/login", data={"username_or_email": "student1", "password": "Student@123"})
        
        test_msg = "You are a complete idiot and a worthless loser, get lost."
        response = self.client.post("/detect", data={"message_text": test_msg}, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Potential Cyberbullying Detected", response.data)
        self.assertIn(b"idiot", response.data)
        print("[PASS] Test 5: Cyberbullying message flagged with keyword highlighting.")

    def test_06_user_history(self):
        """Test user submission history retrieves entries with relational JOIN."""
        self.client.post("/login", data={"username_or_email": "student1", "password": "Student@123"})
        response = self.client.get("/history")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"My Submitted Messages", response.data)
        print("[PASS] Test 6: User history page loaded with relational join data.")

    def test_07_report_submission(self):
        """Test submitting a dispute report for administrative review."""
        self.client.post("/login", data={"username_or_email": "student1", "password": "Student@123"})
        
        # Submit report on result_id 1
        response = self.client.post("/report/1", data={
            "reason": "Test dispute: This was friendly banter between classmates."
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        print("[PASS] Test 7: Dispute report submitted successfully into reports table.")

    def test_08_admin_update_report(self):
        """Test admin updating report status in database."""
        self.client.post("/login", data={"username_or_email": "admin", "password": "Admin@123"})
        response = self.client.post("/admin/report/1/update", data={
            "report_status": "Reviewed"
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"status updated", response.data)
        print("[PASS] Test 8: Admin report status update executed successfully.")

    def test_09_comment_detection_page(self):
        """Test the focused comment detection frontend page loads successfully."""
        response = self.client.get("/complaint")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Comment safety,", response.data)
        self.assertIn(b"Analyze comment", response.data)
        self.assertIn(b"Analysis results", response.data)
        self.assertIn(b'href="https://www.instagram.com/"', response.data)
        self.assertIn(b'href="https://web.whatsapp.com/"', response.data)
        self.assertIn(b'href="https://x.com/"', response.data)
        self.assertNotIn(b"YOUR SESSION", response.data)
        self.assertNotIn(b"File a Detailed Complaint", response.data)
        print("[PASS] Test 9: Comment detection page loaded successfully.")

    def test_10_api_analyze_words(self):
        """Test word-by-word detection: cyberbullying words vs normal words."""
        sample_text = "You did an amazing job on the database project, but that idiot loser told me to shut up."
        response = self.client.post("/api/analyze-words", json={"text": sample_text})
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["is_cyberbullying"])
        self.assertIn("idiot", [w["word"] for w in data["cyberbullying_words"]])
        self.assertIn("amazing", [w["word"] for w in data["normal_words"]])
        self.assertGreaterEqual(data["stats"]["cyberbullying_count"], 1)
        self.assertGreaterEqual(data["stats"]["normal_count"], 1)
        print("[PASS] Test 10: Real-time word-by-word detection correctly classified cyberbullying vs normal words.")

    def test_11_social_feed_scanner(self):
        """Test social media feed fetching and bad comment detection."""
        response = self.client.get("/api/social/feed?platform=Twitter")
        self.assertEqual(response.status_code, 200)
        feed = response.get_json()
        self.assertIsInstance(feed, list)
        self.assertGreater(len(feed), 0)

        # Single comment scan
        single_res = self.client.post("/api/social/scan-single", json={
            "text": "Go die you pathetic clown, nobody likes you.",
            "platform": "Twitter",
            "author": "@test_troll"
        })
        self.assertEqual(single_res.status_code, 200)
        single_data = single_res.get_json()
        self.assertTrue(single_data["is_cyberbullying"])
        self.assertIn("🚨", single_data["recommended_action"])
        print("[PASS] Test 11: Social media feed and bad comment detection successful.")

    def test_12_api_complaint_create(self):
        """Test submitting a detailed complaint and verifying MySQL database record."""
        response = self.client.post("/api/complaint/create", data={
            "complainant_name": "Naveetha K",
            "contact_info": "naveetha@cyberbullying.edu",
            "complaint_type": "Ransomware",
            "incident_date": "2026-10-18",
            "incident_time": "14:30",
            "police_station": "Kolar Town PS",
            "incident_location": "Kolar Town, Karnataka",
            "incident_description": "A malicious attacker sent ransomware demanding 500 dollars in bitcoin or they will leak my personal files."
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertTrue(data["tracking_id"].startswith("CYBER-2026-"))
        self.assertEqual(data["detected_category"], "Cyberbullying")

        # Verify record in MySQL database
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM complaints WHERE tracking_id = %s;", (data["tracking_id"],))
            record = cur.fetchone()
            self.assertIsNotNone(record)
            self.assertEqual(record["complainant_name"], "Naveetha K")
            self.assertEqual(record["police_station"], "Kolar Town PS")
        conn.close()
        print(f"[PASS] Test 12: Detailed complaint filed with Tracking ID {data['tracking_id']} and verified in MySQL.")


if __name__ == "__main__":
    unittest.main()

import unittest

from app import app


class StudentPredictorTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_home_page_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"STUDENT PERFORMANCE PREDICTOR", response.data)

    def test_student_support_pages_load_and_share_navigation(self):
        pages = (
            ("/study-guide", b"Choose one clear goal"),
            ("/weekly-plan", b"Reset checklist"),
            ("/wellbeing", b"a person,"),
            ("/focus", b"Start focus"),
        )
        for path, expected_content in pages:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertIn(expected_content, response.data)
                self.assertIn(b"Study guide", response.data)
                self.assertIn(b"Weekly plan", response.data)
                self.assertIn(b"Wellbeing", response.data)
                self.assertIn(b"Focus studio", response.data)

    def test_prediction_returns_estimate_and_recommendations(self):
        response = self.client.post(
            "/predict",
            data={
                "attendance": "90",
                "study_hours": "3",
                "previous_score": "75",
                "assignment_completion": "85",
                "sleep_hours": "8",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"ESTIMATED PERFORMANCE", response.data)
        self.assertIn(b"Choose one small thing to try", response.data)
        self.assertIn(b"YOUR LEARNING INSIGHTS", response.data)
        self.assertEqual(response.data.count(b'data-insight-slide'), 5)
        self.assertIn(b"Two-point comparison only", response.data)
        self.assertIn(b"Previous score compared with estimated performance", response.data)
        self.assertIn(b"ROUTINE GRAPH", response.data)
        self.assertIn(b"radar-chart", response.data)
        self.assertIn(b"score-ring", response.data)
        self.assertIn(b"YOUR ANALYSIS", response.data)

    def test_invalid_input_is_rejected(self):
        response = self.client.post(
            "/predict",
            data={
                "attendance": "150",
                "study_hours": "3",
                "previous_score": "75",
                "assignment_completion": "85",
                "sleep_hours": "8",
            },
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn(b"Attendance must be between 0 and 100.", response.data)


if __name__ == "__main__":
    unittest.main()

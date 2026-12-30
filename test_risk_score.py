import unittest
from modules.risk_score import calculate_risk


class TestRiskScore(unittest.TestCase):

    def test_empty_entities(self):
        result = calculate_risk([])
        self.assertEqual(result["score"], 0)
        self.assertEqual(result["level"], "Low")

    def test_person_low_risk(self):
        result = calculate_risk([{"label": "PERSON"}])
        self.assertEqual(result["score"], 15)
        self.assertEqual(result["level"], "Low")

    def test_pan_medium_risk(self):
        result = calculate_risk([{"label": "IN_PAN"}])
        self.assertEqual(result["score"], 30)
        self.assertEqual(result["level"], "Medium")

    def test_exact_high_threshold(self):
        entities = [
            {"label": "IN_AADHAAR"},
            {"label": "EMAIL_ADDRESS"},
            {"label": "PERSON"}
        ]
        result = calculate_risk(entities)
        self.assertEqual(result["score"], 70)
        self.assertEqual(result["level"], "High")

    def test_score_capped_at_100(self):
        entities = [
            {"label": "CREDIT_CARD"},
            {"label": "IN_AADHAAR"},
            {"label": "IN_PAN"}
        ]
        result = calculate_risk(entities)
        self.assertEqual(result["score"], 100)
        self.assertEqual(result["level"], "High")

    def test_phone_weight(self):
        result = calculate_risk([{"label": "IN_PHONE"}])
        self.assertEqual(result["score"], 20)

    def test_unknown_label(self):
        result = calculate_risk([{"label": "CUSTOM_ENTITY"}])
        self.assertEqual(result["score"], 10)

    def test_combined_medium_risk(self):
        entities = [
            {"label": "PERSON"},
            {"label": "EMAIL_ADDRESS"}
        ]
        result = calculate_risk(entities)
        self.assertEqual(result["score"], 35)
        self.assertEqual(result["level"], "Medium")


if __name__ == "__main__":
    unittest.main(verbosity=2)
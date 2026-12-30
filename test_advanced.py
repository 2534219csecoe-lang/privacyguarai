
import unittest

from modules.detector import detect_pii
from modules.masker import mask_pii
from modules.risk_score import calculate_risk_score


class TestAdvanced(unittest.TestCase):

    def test_email_case_variations(self):
        text = "USER@EXAMPLE.COM"
        result = detect_pii(text)
        self.assertTrue(any(
            item["label"] == "EMAIL_ADDRESS" for item in result
        ))

    def test_multiple_pii_types(self):
        text = "Contact user@example.com or visit example.com"
        result = detect_pii(text)
        self.assertIsInstance(result, list)
        self.assertGreaterEqual(len(result), 1)

    def test_email_position(self):
        text = "Hello user@example.com"
        result = detect_pii(text)

        emails = [
            item for item in result
            if item["label"] == "EMAIL_ADDRESS"
        ]

        self.assertTrue(emails)

        for item in emails:
            self.assertEqual(
                text[item["start"]:item["end"]],
                item.get("text", text[item["start"]:item["end"]])
            )

    def test_masking_preserves_normal_text(self):
        text = "Hello user@example.com welcome"
        masked = mask_pii(text)

        self.assertIn("Hello", masked)
        self.assertIn("welcome", masked)
        self.assertNotIn("user@example.com", masked)

    def test_masking_multiple_emails(self):
        text = "user1@example.com and user2@example.com"
        masked = mask_pii(text)

        self.assertNotIn("user1@example.com", masked)
        self.assertNotIn("user2@example.com", masked)

    def test_risk_score_is_numeric(self):
        result = calculate_risk_score([])

        self.assertIsInstance(result, dict)
        self.assertIsInstance(
            result["score"], (int, float)
        )

    def test_risk_score_range(self):
        result = calculate_risk_score([])

        self.assertGreaterEqual(result["score"], 0)
        self.assertLessEqual(result["score"], 100)

    def test_detection_returns_list(self):
        result = detect_pii(
            "My email is user@example.com"
        )

        self.assertIsInstance(result, list)

    def test_unicode_input(self):
        result = detect_pii(
            "Hello नमस्ते दुनिया 🌍"
        )

        self.assertIsInstance(result, list)


if __name__ == "__main__":
    unittest.main(verbosity=2)

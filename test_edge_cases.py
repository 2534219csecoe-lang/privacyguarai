
import unittest

from modules.detector import detect_pii
from modules.masker import mask_pii
from modules.risk_score import calculate_risk_score


class TestEdgeCases(unittest.TestCase):

    def test_empty_string(self):
        self.assertEqual(detect_pii(""), [])

    def test_whitespace_input(self):
        result = detect_pii("   ")
        self.assertIsInstance(result, list)

    def test_unicode_text(self):
        result = detect_pii("नमस्ते दुनिया 🌍")
        self.assertIsInstance(result, list)

    def test_email_with_subdomain(self):
        result = detect_pii("Contact: user@mail.example.com")
        self.assertTrue(any(
            item["label"] == "EMAIL_ADDRESS" for item in result
        ))

    def test_multiple_emails(self):
        text = "user1@example.com and user2@example.com"
        result = detect_pii(text)
        emails = [
            item for item in result
            if item["label"] == "EMAIL_ADDRESS"
        ]
        self.assertEqual(len(emails), 2)

    def test_invalid_input_type(self):
        with self.assertRaises(TypeError):
            detect_pii(123)

    def test_email_masking(self):
        text = "Contact user@example.com"
        masked = mask_pii(text)
        self.assertIn("[EMAIL]", masked)
        self.assertNotIn("user@example.com", masked)

    def test_risk_score_structure(self):
        result = calculate_risk_score([])
        self.assertIsInstance(result, dict)
        self.assertIn("score", result)
        self.assertIsInstance(result["score"], (int, float))
        self.assertGreaterEqual(result["score"], 0)
        self.assertLessEqual(result["score"], 100)

    def test_detection_result_structure(self):
        text = "Contact user@example.com"
        results = detect_pii(text)

        for item in results:
            for key in ("start", "end", "label", "category", "source"):
                self.assertIn(key, item)

            self.assertIsInstance(item["start"], int)
            self.assertIsInstance(item["end"], int)
            self.assertLessEqual(item["start"], item["end"])
            self.assertEqual(
                text[item["start"]:item["end"]],
                item.get("text", text[item["start"]:item["end"]])
            )


if __name__ == "__main__":
   unittest.main(verbosity=2)

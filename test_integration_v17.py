
import unittest

from modules.detector import detect_pii
from modules.masker import mask_text


class TestDetectorMaskerIntegration(unittest.TestCase):

    def test_email_detection_and_masking(self):
        text = "Contact me at test@example.com"

        entities = detect_pii(text)
        result = mask_text(text, entities)

        self.assertIn("[EMAIL]", result)
        self.assertNotIn("test@example.com", result)

    def test_phone_detection_and_masking(self):
        text = "My phone number is 9876543210"

        entities = detect_pii(text)
        result = mask_text(text, entities)

        self.assertIn("[PHONE]", result)
        self.assertNotIn("9876543210", result)

    def test_pan_detection_and_masking(self):
        text = "My PAN is ABCDE1234F"

        entities = detect_pii(text)
        result = mask_text(text, entities)

        self.assertIn("[PAN]", result)
        self.assertNotIn("ABCDE1234F", result)

    def test_aadhaar_detection_and_masking(self):
        text = "My Aadhaar number is 1234 5678 9012"

        entities = detect_pii(text)
        result = mask_text(text, entities)

        self.assertIn("[AADHAAR]", result)
        self.assertNotIn("1234 5678 9012", result)

    def test_empty_text(self):
        text = ""

        entities = detect_pii(text)
        result = mask_text(text, entities)

        self.assertEqual(result, "")

    def test_no_pii_text(self):
        text = "Hello, welcome to PrivacyGuardAI."

        entities = detect_pii(text)
        result = mask_text(text, entities)

        self.assertEqual(result, text)


if __name__ == "__main__":
    unittest.main()


import unittest

from modules.detector import detect_pii
from modules.masker import mask_text


class TestUniversalMasking(unittest.TestCase):

    def check_mask(self, text, expected_label):

        entities = detect_pii(text)

        self.assertTrue(
            any(e["label"] == expected_label for e in entities),
            f"{expected_label} not detected"
        )

        result = mask_text(text, entities)

        self.assertIn(
            f"[{expected_label}]",
            result
        )

    def test_pan(self):
        self.check_mask(
            "My PAN is ABCDE1234F.",
            "IN_PAN"
        )

    def test_email(self):
        self.check_mask(
            "Email: rahul@example.com",
            "EMAIL_ADDRESS"
        )

    def test_phone(self):
        self.check_mask(
            "Phone: 9876543210",
            "IN_PHONE"
        )

    def test_aadhaar(self):
        self.check_mask(
            "Aadhaar: 2345 6789 1234",
            "IN_AADHAAR"
        )

    def test_bank_account(self):
        self.check_mask(
            "My bank account number is 123456789012",
            "BANK_ACCOUNT"
        )

    def test_dob(self):
        self.check_mask(
            "My DOB is 12/05/2005",
            "DATE_OF_BIRTH"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)

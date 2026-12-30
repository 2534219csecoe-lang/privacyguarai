
import unittest
from modules.masker import mask_text


class TestMaskerV15(unittest.TestCase):

    def test_pan_person_overlap(self):
        text = "ABCDE1234F"

        entities = [
            {"start": 0, "end": 10, "label": "PERSON"},
            {"start": 0, "end": 10, "label": "IN_PAN"}
        ]

        result = mask_text(text, entities)

        self.assertEqual(result, "[IN_PAN]")

    def test_aadhaar_phone_overlap(self):
        text = "123456789012"

        entities = [
            {"start": 0, "end": 12, "label": "IN_AADHAAR"},
            {"start": 0, "end": 10, "label": "IN_PHONE"}
        ]

        result = mask_text(text, entities)

        self.assertEqual(result, "[IN_AADHAAR]")

    def test_same_position_overlap(self):
        text = "test@gmail.com"

        entities = [
            {"start": 0, "end": 14, "label": "PERSON"},
            {"start": 0, "end": 14, "label": "EMAIL_ADDRESS"}
        ]

        result = mask_text(text, entities)

        self.assertEqual(result, "[EMAIL_ADDRESS]")

    def test_partial_overlap(self):
        text = "ABCDEFGHIJ"

        entities = [
            {"start": 0, "end": 6, "label": "PERSON"},
            {"start": 4, "end": 10, "label": "IN_PAN"}
        ]

        result = mask_text(text, entities)

        self.assertEqual(result, "ABCD[IN_PAN]")

    def test_non_overlapping_entities(self):
        text = "Hello taran and email test@gmail.com"

        entities = [
            {"start": 6, "end": 11, "label": "PERSON"},
            {"start": 22, "end": 36, "label": "EMAIL_ADDRESS"}
        ]

        result = mask_text(text, entities)

        self.assertEqual(
            result,
            "Hello [PERSON] and email [EMAIL_ADDRESS]"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)

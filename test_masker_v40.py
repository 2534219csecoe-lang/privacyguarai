
import unittest
from modules.masker import mask_text


class TestMaskerV40(unittest.TestCase):

    def test_complex_overlapping_entities(self):
        text = "John Smith"
        entities = [
            {"start": 0, "end": 10, "label": "PERSON"},
            {"start": 0, "end": 4, "label": "EMAIL_ADDRESS"},
            {"start": 5, "end": 10, "label": "ORGANIZATION"}
        ]
        self.assertEqual(
            mask_text(text, entities),
            "[EMAIL_ADDRESS] [ORGANIZATION]"
        )

    def test_unicode_hindi(self):
        text = "नमस्ते"
        entities = [
            {"start": 0, "end": len(text), "label": "PERSON"}
        ]
        self.assertEqual(mask_text(text, entities), "[PERSON]")

    def test_empty_entities(self):
        self.assertEqual(mask_text("John Smith", []), "John Smith")

    def test_invalid_start_end(self):
        entities = [
            {"start": 5, "end": 2, "label": "PERSON"}
        ]
        self.assertEqual(mask_text("John", entities), "John")

    def test_boolean_end(self):
        entities = [
            {"start": 0, "end": True, "label": "PERSON"}
        ]
        self.assertEqual(mask_text("John", entities), "John")

    def test_priority_in_phone_and_person(self):
        text = "1234567890"
        entities = [
            {"start": 0, "end": 10, "label": "PERSON"},
            {"start": 0, "end": 10, "label": "IN_PHONE"}
        ]
        self.assertEqual(mask_text(text, entities), "[IN_PHONE]")

    def test_adjacent_different_labels(self):
        text = "JohnSmith"
        entities = [
            {"start": 0, "end": 4, "label": "PERSON"},
            {"start": 4, "end": 9, "label": "ORGANIZATION"}
        ]
        self.assertEqual(
            mask_text(text, entities),
            "[PERSON][ORGANIZATION]"
        )

    def test_duplicate_different_labels(self):
        text = "John"
        entities = [
            {"start": 0, "end": 4, "label": "PERSON"},
            {"start": 0, "end": 4, "label": "IN_AADHAAR"}
        ]
        self.assertEqual(mask_text(text, entities), "[IN_AADHAAR]")

    def test_large_text(self):
        text = "A" * 200000
        entities = [
            {"start": 100000, "end": 100010, "label": "PERSON"}
        ]
        result = mask_text(text, entities)
        self.assertEqual(
            result,
            text[:100000] + "[PERSON]" + text[100010:]
        )

    def test_multiple_non_overlapping(self):
        text = "John met Alice"
        entities = [
            {"start": 0, "end": 4, "label": "PERSON"},
            {"start": 9, "end": 14, "label": "PERSON"}
        ]
        self.assertEqual(
            mask_text(text, entities),
            "[PERSON] met [PERSON]"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
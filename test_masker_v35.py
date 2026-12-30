
import unittest
from modules.masker import mask_text


class TestMaskerV35(unittest.TestCase):

    def test_unicode_text(self):
        text = "नमस्ते John"
        entities = [
            {"start": 7, "end": 11, "label": "PERSON"}
        ]
        self.assertEqual(mask_text(text, entities), "नमस्ते [PERSON]")

    def test_special_characters(self):
        text = "John@#$%"
        entities = [
            {"start": 0, "end": 4, "label": "PERSON"}
        ]
        self.assertEqual(mask_text(text, entities), "[PERSON]@#$%")

    def test_adjacent_entities(self):
        text = "JohnSmith"
        entities = [
            {"start": 0, "end": 4, "label": "PERSON"},
            {"start": 4, "end": 9, "label": "ORGANIZATION"}
        ]
        self.assertEqual(
            mask_text(text, entities),
            "[PERSON][ORGANIZATION]"
        )

    def test_duplicate_entities(self):
        text = "John"
        entities = [
            {"start": 0, "end": 4, "label": "PERSON"},
            {"start": 0, "end": 4, "label": "PERSON"}
        ]
        self.assertEqual(mask_text(text, entities), "[PERSON]")

    def test_multiple_entities(self):
        text = "John works at Google"
        entities = [
            {"start": 0, "end": 4, "label": "PERSON"},
            {"start": 14, "end": 20, "label": "ORGANIZATION"}
        ]
        self.assertEqual(
            mask_text(text, entities),
            "[PERSON] works at [ORGANIZATION]"
        )

    def test_priority_conflict(self):
        text = "123456789012"
        entities = [
            {"start": 0, "end": 12, "label": "PERSON"},
            {"start": 0, "end": 12, "label": "IN_AADHAAR"}
        ]
        self.assertEqual(mask_text(text, entities), "[IN_AADHAAR]")

    def test_empty_text(self):
        self.assertEqual(mask_text("", []), "")

    def test_invalid_entity(self):
        entities = [None, "invalid", 123]
        self.assertEqual(mask_text("John", entities), "John")

    def test_large_text(self):
        text = "A" * 100000
        entities = [
            {"start": 50000, "end": 50010, "label": "PERSON"}
        ]
        result = mask_text(text, entities)
        self.assertEqual(
            result,
            text[:50000] + "[PERSON]" + text[50010:]
        )

    def test_unknown_label(self):
        text = "John"
        entities = [
            {"start": 0, "end": 4, "label": "CUSTOM_ENTITY"}
        ]
        self.assertEqual(
            mask_text(text, entities),
            "[CUSTOM_ENTITY]"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)

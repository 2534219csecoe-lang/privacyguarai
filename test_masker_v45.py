
import unittest
from modules.masker import mask_text


class TestMaskerV45(unittest.TestCase):

    def test_nested_overlapping_entities(self):
        text = "John Smith"

        entities = [
            {"start": 0, "end": 10, "label": "PERSON"},
            {"start": 0, "end": 4, "label": "IN_PAN"},
            {"start": 5, "end": 10, "label": "ORGANIZATION"}
        ]

        self.assertEqual(
            mask_text(text, entities),
            "[IN_PAN] [ORGANIZATION]"
        )

    def test_multiple_priority_conflicts(self):
        text = "1234567890"

        entities = [
            {"start": 0, "end": 10, "label": "PERSON"},
            {"start": 0, "end": 10, "label": "IN_PHONE"},
            {"start": 0, "end": 10, "label": "IN_AADHAAR"}
        ]

        self.assertEqual(
            mask_text(text, entities),
            "[IN_AADHAAR]"
        )

    def test_unicode_mixed_text(self):
        text = "Hello नमस्ते John"

        start = text.index("John")

        entities = [
            {
                "start": start,
                "end": start + 4,
                "label": "PERSON"
            }
        ]

        self.assertEqual(
            mask_text(text, entities),
            "Hello नमस्ते [PERSON]"
        )

    def test_invalid_entity_fields(self):
        entities = [
            {"start": "0", "end": 4, "label": "PERSON"},
            {"start": 0, "end": None, "label": "PERSON"},
            {"start": 0, "end": 4, "label": ""},
            {"start": 0, "end": 4, "label": 123}
        ]

        self.assertEqual(
            mask_text("John", entities),
            "John"
        )

    def test_adjacent_entities(self):
        text = "JohnAlice"

        entities = [
            {"start": 0, "end": 4, "label": "PERSON"},
            {"start": 4, "end": 9, "label": "PERSON"}
        ]

        self.assertEqual(
            mask_text(text, entities),
            "[PERSON][PERSON]"
        )

    def test_duplicate_entities(self):
        text = "Alice"

        entities = [
            {"start": 0, "end": 5, "label": "PERSON"},
            {"start": 0, "end": 5, "label": "PERSON"}
        ]

        self.assertEqual(
            mask_text(text, entities),
            "[PERSON]"
        )

    def test_out_of_bounds_entities(self):
        text = "John"

        entities = [
            {"start": 0, "end": 100, "label": "PERSON"},
            {"start": -1, "end": 2, "label": "EMAIL_ADDRESS"}
        ]

        self.assertEqual(
            mask_text(text, entities),
            "John"
        )

    def test_unknown_label(self):
        text = "Secret"

        entities = [
            {"start": 0, "end": 6, "label": "CUSTOM_DATA"}
        ]

        self.assertEqual(
            mask_text(text, entities),
            "[CUSTOM_DATA]"
        )

    def test_large_text(self):
        text = "A" * 250000

        entities = [
            {"start": 100000, "end": 100010, "label": "PERSON"}
        ]

        result = mask_text(text, entities)

        self.assertEqual(
            result,
            text[:100000] + "[PERSON]" + text[100010:]
        )

    def test_empty_and_invalid_inputs(self):
        self.assertEqual(mask_text("", []), "")
        self.assertIsNone(mask_text(None, []))
        self.assertEqual(mask_text("John", None), "John")


if __name__ == "__main__":
    unittest.main(verbosity=2)


import unittest
from modules.masker import mask_text


class TestMaskerV16(unittest.TestCase):

    def test_empty_text(self):
        text = ""
        entities = []

        result = mask_text(text, entities)

        self.assertEqual(result, "")

    def test_empty_entities(self):
        text = "Hello PrivacyGuardAI"

        result = mask_text(text, [])

        self.assertEqual(result, text)

    def test_invalid_label(self):
        text = "Hello John"

        entities = [{
            "start": 6,
            "end": 10,
            "label": "UNKNOWN_LABEL"
        }]

        result = mask_text(text, entities)

        self.assertEqual(result, "Hello [UNKNOWN_LABEL]")

    def test_duplicate_entities(self):
        text = "John"

        entities = [
            {
                "start": 0,
                "end": 4,
                "label": "PERSON"
            },
            {
                "start": 0,
                "end": 4,
                "label": "PERSON"
            }
        ]

        result = mask_text(text, entities)

        self.assertEqual(result, "[PERSON]")

    def test_boundary_positions(self):
        text = "John Smith"

        entities = [
            {
                "start": 0,
                "end": 4,
                "label": "PERSON"
            },
            {
                "start": 5,
                "end": 10,
                "label": "PERSON"
            }
        ]

        result = mask_text(text, entities)

        self.assertEqual(
            result,
            "[PERSON] [PERSON]"
        )

    def test_entity_at_end(self):
        text = "Contact John"

        entities = [{
            "start": 8,
            "end": 12,
            "label": "PERSON"
        }]

        result = mask_text(text, entities)

        self.assertEqual(result, "Contact [PERSON]")


if __name__ == "__main__":
    unittest.main(verbosity=2)


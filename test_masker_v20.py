
import unittest
from modules.masker import mask_text


class TestMaskerV20(unittest.TestCase):

    def test_overlapping_entities(self):
        text = "John Smith"

        entities = [
            {
                "start": 0,
                "end": 10,
                "label": "PERSON"
            },
            {
                "start": 0,
                "end": 4,
                "label": "EMAIL_ADDRESS"
            }
        ]

        result = mask_text(text, entities)

        self.assertEqual(result, "[EMAIL_ADDRESS] Smith")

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

    def test_adjacent_entities(self):
        text = "JohnSmith"

        entities = [
            {
                "start": 0,
                "end": 4,
                "label": "PERSON"
            },
            {
                "start": 4,
                "end": 9,
                "label": "PERSON"
            }
        ]

        result = mask_text(text, entities)

        self.assertEqual(result, "[PERSON][PERSON]")

    def test_empty_text(self):
        text = ""
        entities = []

        result = mask_text(text, entities)

        self.assertEqual(result, "")

    def test_unknown_label(self):
        text = "John"

        entities = [
            {
                "start": 0,
                "end": 4,
                "label": "CUSTOM_ENTITY"
            }
        ]

        result = mask_text(text, entities)

        self.assertEqual(result, "[CUSTOM_ENTITY]")


if __name__ == "__main__":
    unittest.main(verbosity=2)

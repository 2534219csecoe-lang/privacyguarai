
import unittest
from modules.masker import mask_text


class TestMaskerV21(unittest.TestCase):

    def test_negative_indexes(self):
        text = "Hello John"

        entities = [
            {
                "start": -5,
                "end": 10,
                "label": "PERSON"
            }
        ]

        result = mask_text(text, entities)

        self.assertEqual(result, text)

    def test_out_of_range_indexes(self):
        text = "Hello John"

        entities = [
            {
                "start": 6,
                "end": 100,
                "label": "PERSON"
            }
        ]

        result = mask_text(text, entities)

        self.assertEqual(result, text)

    def test_missing_entity_fields(self):
        text = "Hello John"

        entities = [
            {
                "start": 6
            },
            {
                "end": 10
            },
            {}
        ]

        result = mask_text(text, entities)

        self.assertEqual(result, text)

    def test_invalid_entity_objects(self):
        text = "Hello John"

        entities = [
            None,
            "invalid",
            123,
            {
                "start": 6,
                "end": 10,
                "label": "PERSON"
            }
        ]

        result = mask_text(text, entities)

        self.assertEqual(result, "Hello [PERSON]")

    def test_multiple_overlapping_labels(self):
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
                "label": "IN_PAN"
            },
            {
                "start": 0,
                "end": 4,
                "label": "EMAIL_ADDRESS"
            }
        ]

        result = mask_text(text, entities)

        self.assertEqual(result, "[IN_PAN] Smith")


if __name__ == "__main__":
    unittest.main(verbosity=2)

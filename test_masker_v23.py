
import unittest
from modules.masker import mask_text


class TestMaskerV23(unittest.TestCase):

    def test_mask_at_start(self):
        text = "John is here"

        entities = [{
            "start": 0,
            "end": 4,
            "label": "PERSON"
        }]

        result = mask_text(text, entities)

        self.assertEqual(result, "[PERSON] is here")

    def test_mask_at_end(self):
        text = "Hello John"

        entities = [{
            "start": 6,
            "end": 10,
            "label": "PERSON"
        }]

        result = mask_text(text, entities)

        self.assertEqual(result, "Hello [PERSON]")

    def test_multiple_separated_entities(self):
        text = "John lives with Smith"

        entities = [
            {
                "start": 0,
                "end": 4,
                "label": "PERSON"
            },
            {
                "start": 16,
                "end": 21,
                "label": "PERSON"
            }
        ]

        result = mask_text(text, entities)

        self.assertEqual(
            result,
            "[PERSON] lives with [PERSON]"
        )

    def test_unicode_emoji_text(self):
        text = "Hello 😊 John"

        entities = [{
            "start": 8,
            "end": 12,
            "label": "PERSON"
        }]

        result = mask_text(text, entities)

        self.assertEqual(result, "Hello 😊 [PERSON]")

    def test_same_position_different_priority(self):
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
                "label": "IN_PAN"
            }
        ]

        result = mask_text(text, entities)

        self.assertEqual(result, "[IN_PAN]")


if __name__ == "__main__":
    unittest.main(verbosity=2)

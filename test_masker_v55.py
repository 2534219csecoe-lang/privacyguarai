
import unittest
from modules.masker import mask_text


class TestMaskerV55(unittest.TestCase):

    def test_unicode_person_masking(self):
        text = "Hello नमस्ते John"

        start = text.index("John")

        entities = [
            {
                "start": start,
                "end": start + len("John"),
                "label": "PERSON"
            }
        ]

        result = mask_text(text, entities)

        self.assertEqual(
            result,
            "Hello नमस्ते [PERSON]"
        )

    def test_duplicate_entities(self):
        text = "taran"

        entities = [
            {
                "start": 0,
                "end": 5,
                "label": "PERSON"
            },
            {
                "start": 0,
                "end": 5,
                "label": "PERSON"
            }
        ]

        result = mask_text(text, entities)

        self.assertEqual(result, "[PERSON]")


if __name__ == "__main__":
    unittest.main(verbosity=2)


import unittest
from modules.masker import mask_text


class TestMaskerV19(unittest.TestCase):

    def test_unicode_text(self):
        text = "Hello नमस्ते taran"

        detected_entities = [
            {
                "start": 13,
                "end": 18,
                "label": "PERSON"
            }
        ]

        result = mask_text(text, detected_entities)

        self.assertEqual(result, "Hello नमस्ते [PERSON]")

    def test_multiple_pii(self):
        text = "taran email test@gmail.com"

        entities = [
            {
                "start": 0,
                "end": 5,
                "label": "PERSON"
            },
            {
                "start": 12,
                "end": 26,
                "label": "EMAIL_ADDRESS"
            }
        ]

        result = mask_text(text, entities)

        self.assertEqual(
            result,
            "[PERSON] email [EMAIL_ADDRESS]"
        )

    def test_invalid_entity_data(self):
        text = "Hello John"

        entities = [
            {
                "start": "invalid",
                "end": 10,
                "label": "PERSON"
            },
            {
                "start": 6,
                "end": 10,
                "label": "PERSON"
            }
        ]

        result = mask_text(text, entities)

        self.assertEqual(result, "Hello [PERSON]")

    def test_long_text(self):
        text = "Hello " * 1000 + "John"

        start = len(text) - 4
        end = len(text)

        entities = [{
            "start": start,
            "end": end,
            "label": "PERSON"
        }]

        result = mask_text(text, entities)

        self.assertTrue(result.endswith("[PERSON]"))
        self.assertNotIn("John", result)

    def test_repeated_masking(self):
        text = "John"

        entities = [{
            "start": 0,
            "end": 4,
            "label": "PERSON"
        }]

        first_result = mask_text(text, entities)
        second_result = mask_text(text, entities)

        self.assertEqual(first_result, second_result)
        self.assertEqual(first_result, "[PERSON]")


if __name__ == "__main__":
    unittest.main(verbosity=2)

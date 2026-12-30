
import unittest
from modules.masker import mask_text


class TestMaskerV22(unittest.TestCase):

    def test_hindi_english_mixed_text(self):
        text = "Hello नमस्ते taran"

        entities = [{
            "start": 13,
            "end": 18,
            "label": "PERSON"
        }]

        result = mask_text(text, entities)

        self.assertEqual(result, "Hello नमस्ते [PERSON]")

    def test_special_characters(self):
        text = "Hello @taran!"

        entities = [{
            "start": 7,
            "end": 12,
            "label": "PERSON"
        }]

        result = mask_text(text, entities)

        self.assertEqual(result, "Hello @[PERSON]!")

    def test_multiple_pii(self):
        text = "taran test@gmail.com"

        entities = [
            {
                "start": 0,
                "end": 5,
                "label": "PERSON"
            },
            {
                "start": 6,
                "end": 20,
                "label": "EMAIL_ADDRESS"
            }
        ]

        result = mask_text(text, entities)

        self.assertEqual(
            result,
            "[PERSON] [EMAIL_ADDRESS]"
        )

    def test_large_input(self):
        text = "Hello " * 10000 + "John"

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

    def test_empty_entities(self):
        text = "Hello John"

        result = mask_text(text, [])

        self.assertEqual(result, text)


if __name__ == "__main__":
    unittest.main(verbosity=2)

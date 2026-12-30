
import unittest
from modules.masker import mask_text


class TestMaskerV24(unittest.TestCase):

    def test_boolean_indexes(self):
        text = "John"

        entities = [{
            "start": True,
            "end": 4,
            "label": "PERSON"
        }]

        result = mask_text(text, entities)

        self.assertEqual(result, text)

    def test_float_indexes(self):
        text = "Hello John"

        entities = [{
            "start": 6.0,
            "end": 10,
            "label": "PERSON"
        }]

        result = mask_text(text, entities)

        self.assertEqual(result, text)

    def test_invalid_label(self):
        text = "John"

        entities = [{
            "start": 0,
            "end": 4,
            "label": None
        }]

        result = mask_text(text, entities)

        self.assertEqual(result, text)

    def test_non_string_label(self):
        text = "John"

        entities = [{
            "start": 0,
            "end": 4,
            "label": 123
        }]

        result = mask_text(text, entities)

        self.assertEqual(result, text)

    def test_non_list_entities(self):
        text = "Hello John"

        result = mask_text(text, None)

        self.assertEqual(result, text)


if __name__ == "__main__":
    unittest.main(verbosity=2)

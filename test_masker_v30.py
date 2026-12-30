import unittest
from modules.masker import mask_text


class TestMaskerV30(unittest.TestCase):

    def test_none_text(self):
        self.assertIsNone(mask_text(None, []))

    def test_invalid_entities_type(self):
        self.assertEqual(mask_text("John", None), "John")

    def test_invalid_entity_object(self):
        entities = ["invalid", None, 123]
        self.assertEqual(mask_text("John", entities), "John")

    def test_negative_start(self):
        entities = [{"start": -1, "end": 4, "label": "PERSON"}]
        self.assertEqual(mask_text("John", entities), "John")

    def test_out_of_range_end(self):
        entities = [{"start": 0, "end": 10, "label": "PERSON"}]
        self.assertEqual(mask_text("John", entities), "John")

    def test_boolean_indexes(self):
        entities = [{"start": True, "end": 4, "label": "PERSON"}]
        self.assertEqual(mask_text("John", entities), "John")

    def test_empty_label(self):
        entities = [{"start": 0, "end": 4, "label": ""}]
        self.assertEqual(mask_text("John", entities), "John")

    def test_unknown_label(self):
        entities = [{"start": 0, "end": 4, "label": "CUSTOM"}]
        self.assertEqual(mask_text("John", entities), "[CUSTOM]")

    def test_priority_conflict(self):
        text = "123456789012"
        entities = [
            {"start": 0, "end": 12, "label": "PERSON"},
            {"start": 0, "end": 12, "label": "IN_AADHAAR"}
        ]
        self.assertEqual(mask_text(text, entities), "[IN_AADHAAR]")

    def test_multiple_overlapping_entities(self):
        text = "John Smith"
        entities = [
            {"start": 0, "end": 10, "label": "PERSON"},
            {"start": 0, "end": 4, "label": "EMAIL_ADDRESS"},
            {"start": 5, "end": 10, "label": "ORGANIZATION"}
        ]
        self.assertEqual(
            mask_text(text, entities),
            "[EMAIL_ADDRESS] [ORGANIZATION]"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
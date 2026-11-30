import unittest

from app.backend.services.gemini_contract import gemini_response_schema


class GeminiContractTests(unittest.TestCase):
    def test_required_fields_are_declared_at_every_level(self):
        def verify(schema):
            properties = schema.get("properties", {})
            self.assertLessEqual(set(schema.get("required", [])), properties.keys())
            for definition in properties.values():
                verify(definition)
            if "items" in schema:
                verify(schema["items"])

        schema = gemini_response_schema()
        self.assertIn("eligibility", schema["required"])
        verify(schema)

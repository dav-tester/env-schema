import unittest

from env_schema import EnvSchema, EnvValidationError, Field


class EnvSchemaTests(unittest.TestCase):
    def test_strings_and_defaults(self):
        schema = EnvSchema({"HOST": str, "PORT": Field(type=int, default=8080)})
        out = schema.load({"HOST": "localhost"})
        self.assertEqual(out, {"HOST": "localhost", "PORT": 8080})

    def test_missing_required(self):
        schema = EnvSchema({"HOST": True})
        with self.assertRaises(EnvValidationError) as ctx:
            schema.load({})
        self.assertIn("missing required variable", ctx.exception.problems[0])

    def test_int_coercion(self):
        schema = EnvSchema({"PORT": int})
        self.assertEqual(schema.load({"PORT": "3000"})["PORT"], 3000)

    def test_bad_int_is_reported(self):
        schema = EnvSchema({"PORT": int})
        problems = schema.validate({"PORT": "abc"})
        self.assertEqual(len(problems), 1)
        self.assertIn("not an integer", problems[0])

    def test_float_coercion(self):
        schema = EnvSchema({"RATIO": float})
        self.assertEqual(schema.load({"RATIO": "0.25"})["RATIO"], 0.25)

    def test_bool_coercion(self):
        schema = EnvSchema({"DEBUG": bool})
        self.assertIs(schema.load({"DEBUG": "yes"})["DEBUG"], True)
        self.assertIs(schema.load({"DEBUG": "off"})["DEBUG"], False)

    def test_bad_bool(self):
        schema = EnvSchema({"DEBUG": bool})
        self.assertIn("not a boolean", schema.validate({"DEBUG": "maybe"})[0])

    def test_list_coercion(self):
        schema = EnvSchema({"HOSTS": list})
        self.assertEqual(schema.load({"HOSTS": "a, b ,c"})["HOSTS"], ["a", "b", "c"])

    def test_choices(self):
        schema = EnvSchema({"MODE": Field(type=str, choices=["dev", "prod"])})
        self.assertEqual(schema.load({"MODE": "dev"})["MODE"], "dev")
        self.assertIn("is not one of", schema.validate({"MODE": "staging"})[0])

    def test_all_problems_are_collected(self):
        schema = EnvSchema({"A": int, "B": int, "C": True})
        problems = schema.validate({"A": "x", "B": "y"})
        self.assertEqual(len(problems), 3)

    def test_prefix(self):
        schema = EnvSchema({"PORT": int}, prefix="APP_")
        self.assertEqual(schema.load({"APP_PORT": "80"})["PORT"], 80)

    def test_strict_rejects_unknown_variables(self):
        schema = EnvSchema({"PORT": int}, prefix="APP_", strict=True)
        problems = schema.validate({"APP_PORT": "80", "APP_EXTRA": "1"})
        self.assertEqual(len(problems), 1)
        self.assertIn("unknown variable", problems[0])

    def test_non_strict_ignores_unknown_variables(self):
        schema = EnvSchema({"PORT": int}, prefix="APP_")
        self.assertEqual(schema.validate({"APP_PORT": "80", "APP_EXTRA": "1"}), [])

    def test_optional_field_returns_none(self):
        schema = EnvSchema({"OPTIONAL": False})
        self.assertIsNone(schema.load({})["OPTIONAL"])

    def test_dict_shorthand(self):
        schema = EnvSchema({"PORT": {"type": int, "default": 1}})
        self.assertEqual(schema.load({})["PORT"], 1)

    def test_bad_spec_raises_type_error(self):
        with self.assertRaises(TypeError):
            EnvSchema({"PORT": 42})


if __name__ == "__main__":
    unittest.main()

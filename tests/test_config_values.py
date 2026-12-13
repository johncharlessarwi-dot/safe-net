import math
import unittest

from config_values import bounded_config_value


class BoundedConfigValueTests(unittest.TestCase):
    def test_accepts_values_inside_inclusive_bounds(self):
        self.assertEqual(bounded_config_value("3", 3, int, 0, 50), 3)
        self.assertEqual(bounded_config_value("50", 3, int, 0, 50), 50)
        self.assertEqual(bounded_config_value("12.5", 3.0, float, 0.0, 50.0), 12.5)

    def test_uses_default_for_values_outside_bounds(self):
        self.assertEqual(bounded_config_value("-1", 3, int, 0, 50), 3)
        self.assertEqual(bounded_config_value("51", 3, int, 0, 50), 3)

    def test_uses_default_for_malformed_or_missing_values(self):
        for raw in ("", None, "not-a-number"):
            with self.subTest(raw=raw):
                self.assertEqual(bounded_config_value(raw, 3, int, 0, 50), 3)

    def test_rejects_non_finite_float_values(self):
        for raw in ("nan", "inf", "-inf"):
            with self.subTest(raw=raw):
                self.assertEqual(bounded_config_value(raw, 3.0, float, 0.0, 50.0), 3.0)


if __name__ == "__main__":
    unittest.main()

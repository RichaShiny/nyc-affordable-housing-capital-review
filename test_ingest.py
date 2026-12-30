import unittest
from ingest import FIELD, load, validate


class CensusTests(unittest.TestCase):
    def test_snapshot(self):
        self.assertGreater(len(load()), 730)

    def test_validation(self):
        def row(day, count):
            return {"date_of_census": f"2025-01-0{day}", FIELD: count}
        first = row(1, "3")
        self.assertEqual(validate([row(2, "4"), first])[0][1], 3)
        for bad in [[], [first, first], [first, row(3, "1")],
                    [row(1, "-1")], [row(1, "")]]:
            with self.assertRaises(ValueError):
                validate(bad)

from datetime import date
import unittest
from unittest.mock import patch

from forecast_view import ROOT, render


class ForecastViewTests(unittest.TestCase):
    def test_offline_page_matches_results(self):
        html = render()
        self.assertEqual((ROOT / "forecast.html").read_text(), html)
        self.assertNotIn("/*DATA*/", html)
        self.assertNotIn("<script src=", html)

    @patch("forecast_view.load", return_value=[(date(2000, 1, 1), 1)])
    def test_stale_results(self, _load):
        with self.assertRaisesRegex(ValueError, "Refresh"):
            render()

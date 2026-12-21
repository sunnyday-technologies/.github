"""Offline checks. Uses no GitHub credentials, network or local project data."""
import datetime as dt
import unittest
import xml.etree.ElementTree as ET
from unittest.mock import patch

import collect
import render


class PrinterTests(unittest.TestCase):
    def test_close_on_unexpected_visibility(self):
        repo = dict(name="example", owner={"login": collect.ORG}, visibility="public",
                    private=False, fork=False, archived=False, disabled=False, size=10)
        with patch.object(collect, "read", return_value=[
                repo, dict(repo, name=".github"), dict(repo, name="mirror", fork=True),
                dict(repo, name="archive", archived=True)]):
            self.assertEqual(collect.repositories(), ["example"])
        with patch.object(collect, "read", return_value=[dict(repo, private=True)]):
            with self.assertRaises(ValueError):
                collect.repositories()

    def test_github_day_order(self):
        row = dict(week=1766880000, days=[1, 0, 0, 0, 0, 0, 2], total=3)
        calendar = collect.days([row])
        self.assertEqual(calendar[dt.date(2025, 12, 28)], 1)
        self.assertEqual(calendar[dt.date(2026, 1, 3)], 2)
        for rows in [[], [row, row], [dict(row, total=5)], [dict(row, days=[3])]]:
            with self.assertRaises(ValueError):
                collect.days(rows)

    def test_partial_data_cannot_replace_artwork(self):
        with patch('builtins.print'), patch.object(collect, "repositories", return_value=["waiting"]), \
             patch.object(collect, "read", return_value={}), patch.object(collect.time, "sleep"):
            with self.assertRaises(ValueError):
                collect.collect()

    def test_svg_is_self_contained_and_loopable(self):
        for stride in (1, 3, 9):
            counts = {(dt.date(2025, 12, 28) + dt.timedelta(days=i)).isoformat():
                      12 if i % stride == 0 else 0 for i in range(364)}
            svg = render.render(counts)
            self.assertEqual(svg, render.render(counts))
            self.assertIn("prefers-reduced-motion", svg)
            self.assertNotIn("<script", svg)
            root = ET.fromstring(svg)
            ids = {el.get("id") for el in root.iter() if el.get("id")}
            for el in root.iter():
                ref = el.get("{http://www.w3.org/1999/xlink}href")
                if ref:
                    self.assertTrue(ref.startswith("#") and ref[1:] in ids)
                if el.get("keyTimes"):
                    times = [float(v) for v in el.get("keyTimes").split(";")]
                    values = el.get("values").split(";")
                    self.assertEqual(len(times), len(values))
                    self.assertEqual(times, sorted(set(times)))
                    self.assertEqual((times[0], times[-1]), (0, 1))
                    self.assertEqual(values[0], values[-1])
            self.assertEqual(len(root.findall(".//{*}animate")), 2 * sum(v > 0 for v in counts.values()))


if __name__ == "__main__":
    unittest.main()

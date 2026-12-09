"""Regression: every original airport pictogram participates in label layout."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class AirportLabelTests(unittest.TestCase):
    def test_airport_pictogram_inventory(self):
        svg = (ROOT / "map.svg").read_text(encoding="utf-8")
        source = (ROOT / "index.html").read_text(encoding="utf-8")
        actual = set(re.findall(r'<path id="([^"]+)" class="(?:st68|st84)"', svg))
        registered = set(json.loads(re.search(r'const airportSymbolIds=(\[[^\n]+\]);', source).group(1)))
        self.assertEqual(actual, registered)
        self.assertEqual(len(registered), 18)

    def test_m60_labels_are_paired_with_original_icons(self):
        source = (ROOT / "index.html").read_text(encoding="utf-8")
        pairs = json.loads(re.search(r'const airportTransferIcons=(\{[^\n]+\});', source).group(1))
        self.assertEqual({k: pairs[k] for k in ("fa-new_11728", "fa-new_11736", "fa-new_11744")}, {
            "fa-new_11728": "path14492",
            "fa-new_11736": "path47613",
            "fa-new_11744": "path47635",
        })

    def test_airport_clearance_is_not_subject_to_small_dot_cutoff(self):
        source = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn(
            "if(airportSymbolIds.includes(el.id))airportBoxes.set(el.id,b);\n   else obstacles.push(b);",
            source,
        )
        self.assertIn(
            "for(const o of labelScene.airportBoxes.values())if(overlaps(o,extent))reserve(o,.75/scale);",
            source,
        )


import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from toronto import asset_id, check_assets, outline, fountain


class TorontoTests(unittest.TestCase):
    def test_renumbering_rows_cannot_replace_a_missing_asset_id(self):
        for row_number in (1, 44):
            self.assertEqual(asset_id({"_id": row_number, "ASSET_ID": 42}), "42")
        for value in (None, "", "   ", "None", "null", True, 1.5):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "ASSET_ID"):
                asset_id({"_id": 57, "ASSET_ID": value})
        with self.assertRaisesRegex(ValueError, "ASSET_ID"):
            asset_id({"_id": 57})

    def test_shared_water_asset_requires_distinct_mapped_points(self):
        first = dict(kind="Fountain", id="989056", xy=[-79.347163, 43.646813])
        other = dict(first, xy=[-79.348190, 43.644985])
        check_assets([first, other])
        with self.assertRaisesRegex(ValueError, "Ambiguous Toronto Fountain"):
            check_assets([first, dict(first, name="Different name")])
        with self.assertRaisesRegex(ValueError, "Ambiguous Toronto Washroom"):
            check_assets([dict(row, kind="Washroom") for row in [first, other]])

    def test_dissolve_shared_edges(self):
        def box(x):
            ring = [[x, 0], [x + 1, 0], [x + 1, 1], [x, 1], [x, 0]]
            return dict(geometry=dict(type="MultiPolygon", coordinates=[[ring]]))

        self.assertEqual(len(outline([box(0), box(1)])), 7)
        with self.assertRaises(ValueError):
            outline([box(0), box(2)])

    def test_types_status_and_dates(self):
        p = dict(
            TYPE="Dog Fountain",
            ASSET_ID=42,
            LOCATION="Park",
            ALTERNATIVE_NAME="None",
            ADDRESS="None",
            LOCATION_DETAILS="None",
            Reason="Maintenance",
            Status="2",
            PostedDate="2025-08-01",
        )
        row = dict(
            properties=p, geometry=dict(type="MultiPoint", coordinates=[[-79.4, 43.7]])
        )
        self.assertIsNone(fountain(row))
        p["TYPE"] = "Water Tap"
        self.assertIsNone(fountain(row))
        p["TYPE"] = "Drinking Fountain, Dog Fountain"
        self.assertFalse(fountain(row)["markedOpen"])
        self.assertIn("Service alert · 2025-08-01", fountain(row)["note"])
        p["Status"] = "1"
        self.assertTrue(fountain(row)["markedOpen"])

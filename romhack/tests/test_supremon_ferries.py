import sys
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS_DIR))
import apply_supremon_ferries as ferries


class SupremonFerryTests(unittest.TestCase):
    def test_town_receives_a_single_captain(self):
        town = {"id": "MAP_LUMEN_TOWN", "object_events": []}
        updated = ferries.town_with_captain(town)
        captains = [event for event in updated["object_events"] if event.get("script") == "LumenTown_EventScript_FerryCaptain"]
        self.assertEqual(len(captains), 1)
        self.assertEqual(captains[0]["graphics_id"], "OBJ_EVENT_GFX_SAILOR")
        self.assertEqual(captains[0]["x"], 17)
        self.assertIn("object_events", town)
        with self.assertRaises(ValueError):
            ferries.town_with_captain(updated)

    def test_port_maps_retain_dock_objects_but_remove_wrong_island_warp(self):
        template = {
            "id": "MAP_ONE_ISLAND_HARBOR",
            "name": "OneIsland_Harbor",
            "layout": "LAYOUT_ISLAND_HARBOR",
            "region_map_section": "MAPSEC_ONE_ISLAND",
            "warp_events": [{"x": 8, "y": 2, "dest_map": "MAP_ONE_ISLAND", "dest_warp_id": "3"}],
            "object_events": [
                {"type": "object", "graphics_id": "OBJ_EVENT_GFX_SEAGALLOP", "script": "0x0"},
                {"type": "object", "graphics_id": "OBJ_EVENT_GFX_SAILOR", "script": "OneIsland_Harbor_EventScript_Sailor"},
            ],
        }
        lumen = ferries.port_map_from_template(template, map_id="MAP_LUMEN_HARBOR", name="LumenHarbor", section="MAPSEC_PALLET_TOWN", script_prefix="LumenHarbor")
        amber = ferries.port_map_from_template(template, map_id="MAP_AMBERPORT", name="Amberport", section="MAPSEC_ONE_ISLAND", script_prefix="Amberport")
        self.assertEqual(lumen["layout"], "LAYOUT_ISLAND_HARBOR")
        self.assertEqual(lumen["warp_events"], [])
        self.assertEqual(lumen["object_events"][1]["script"], "LumenHarbor_EventScript_Sailor")
        self.assertEqual(amber["object_events"][1]["script"], "Amberport_EventScript_Sailor")
        self.assertEqual(amber["name"], "Amberport")
        self.assertEqual(template["warp_events"][0]["dest_map"], "MAP_ONE_ISLAND")

    def test_ferry_maps_register_in_separate_map_groups(self):
        groups = {
            "gMapGroup_IndoorPallet": ["PalletTown"],
            "gMapGroup_IndoorThreeIslandRoute": ["ThreeIsland_Harbor"],
        }
        updated = ferries.map_groups_with_ferries(groups)
        self.assertIn("LumenHarbor", updated["gMapGroup_IndoorPallet"])
        self.assertIn("Amberport", updated["gMapGroup_IndoorThreeIslandRoute"])
        self.assertNotIn("LumenHarbor", groups["gMapGroup_IndoorPallet"])
        with self.assertRaises(ValueError):
            ferries.map_groups_with_ferries(updated)

    def test_ferry_scripts_have_a_badge_gate_and_round_trip(self):
        patcher = (TOOLS_DIR / "apply_supremon_ferries.py").read_text(encoding="utf-8")
        self.assertIn("goto_if_unset FLAG_BADGE01_GET, LumenTown_EventScript_FerryLocked", patcher)
        self.assertIn("warp MAP_LUMEN_HARBOR, 8, 4", patcher)
        self.assertIn("warp MAP_AMBERPORT, 8, 4", patcher)
        self.assertIn("warp MAP_LUMEN_TOWN, 10, 15", patcher)
        self.assertIn("The voyage crosses into the VEYRA ISLES", patcher)


if __name__ == "__main__":
    unittest.main()

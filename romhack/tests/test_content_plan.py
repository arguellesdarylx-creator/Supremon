import json
import unittest
from pathlib import Path

PLAN_PATH = Path(__file__).resolve().parents[1] / "data" / "content_plan.json"


class SupremonContentPlanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))

    def test_confirmed_scope_is_preserved(self):
        req = self.plan["requirements"]
        self.assertEqual(req["unique_creatures"], 329)
        self.assertEqual(req["playable_types"], 20)
        self.assertEqual(req["gyms"], 20)
        self.assertEqual(req["regions"], 3)
        self.assertTrue(req["ferry_travel"])

    def test_regions_and_ferries_are_grounded(self):
        regions = {r["id"]: r for r in self.plan["regions"]}
        self.assertEqual(set(regions), {"aurelia", "veyra", "astralis"})
        ports = set()
        for r in regions.values():
            ports.update(r["ports"])
        ports.add("ShatterRim")
        ferries = self.plan["ferries"]
        self.assertGreaterEqual(len(ferries), 4)
        for line in ferries:
            self.assertNotEqual(line["from"], line["to"])
            self.assertIn(line["from"], ports)
            self.assertIn(line["to"], ports)
            self.assertTrue(line["return_trip"])
            self.assertGreaterEqual(line["unlock_after_badge"], 1)
            self.assertLessEqual(line["unlock_after_badge"], 20)

    def test_exactly_twenty_gyms_one_per_playable_type(self):
        gyms = self.plan["gyms"]
        self.assertEqual(len(gyms), 20)
        self.assertEqual([g["number"] for g in gyms], list(range(1, 21)))
        self.assertEqual(len({g["type"] for g in gyms}), 20)
        type_ids = json.loads((Path(__file__).resolve().parents[1] / "data" / "type_system.json").read_text(encoding="utf-8"))["type_order"]
        self.assertEqual({g["type"] for g in gyms}, set(type_ids))
        self.assertEqual(len({g["leader"] for g in gyms}), 20)
        for gym in gyms:
            self.assertTrue(gym["team_levels"])
            self.assertEqual(sorted(gym["team_levels"]), gym["team_levels"])
            self.assertTrue(all(1 <= level <= 100 for level in gym["team_levels"]))
            self.assertTrue(gym["signature"])
            self.assertTrue(gym["mechanic"])

    def test_gym_level_curve_is_non_decreasing(self):
        max_levels = [max(g["team_levels"]) for g in self.plan["gyms"]]
        self.assertEqual(max_levels, sorted(max_levels))
        self.assertLess(max_levels[0], 20)
        self.assertGreaterEqual(max_levels[-1], 90)
        champion = self.plan["postgame"]["champion"]
        self.assertEqual(champion["team_level"], 100)

    def test_starter_lines_have_three_stages_and_original_designs(self):
        starters = self.plan["starters"]
        self.assertEqual(len(starters), 3)
        self.assertEqual({s["type"][0] for s in starters}, {"GRASS", "FIRE", "WATER"})
        for starter in starters:
            self.assertTrue(starter["design"])
            self.assertEqual(len(starter["evolutions"]), 3)
            self.assertEqual(starter["evolutions"][0]["name"], starter["name"])
            self.assertLess(starter["evolutions"][1]["level"], starter["evolutions"][2]["level"])
            self.assertTrue(starter["evolutions"][2].get("secondary_type"))

    def test_story_has_four_progression_acts(self):
        acts = self.plan["story"]["acts"]
        self.assertEqual([a["act"] for a in acts], [1,2,3,4])
        self.assertTrue(all(len(a["beats"]) >= 4 for a in acts))
        self.assertIn("The Shatter", [a["title"] for a in acts])

    def test_roster_does_not_claim_unmade_assets_are_complete(self):
        roster = self.plan["roster_production"]
        self.assertEqual(roster["total_species"], 329)
        self.assertIn("distinct silhouette", roster["content_rule"])
        self.assertIn("Do not call the roster complete", roster["release_gate"])


if __name__ == "__main__":
    unittest.main()

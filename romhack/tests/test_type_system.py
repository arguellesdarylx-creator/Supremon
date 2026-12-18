import json
import unittest
from pathlib import Path

SPEC_PATH = Path(__file__).resolve().parents[1] / "data" / "type_system.json"


class SupremonTypeSystemTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
        cls.order = cls.spec["type_order"]
        cls.matrix = cls.spec["matrix"]
        cls.ids = cls.spec["type_ids"]

    def test_exactly_twenty_playable_types(self):
        self.assertEqual(len(self.order), 20)
        self.assertEqual(len(set(self.order)), 20)
        self.assertEqual(set(self.order), set(self.ids))
        self.assertTrue({"LIGHT", "SOUND", "COSMIC"}.issubset(self.order))
        self.assertNotIn("MYSTERY", self.order)

    def test_fire_red_type_ids_are_preserved(self):
        original = {
            "NORMAL": 0, "FIGHTING": 1, "FLYING": 2, "POISON": 3,
            "GROUND": 4, "ROCK": 5, "BUG": 6, "GHOST": 7, "STEEL": 8,
            "FIRE": 10, "WATER": 11, "GRASS": 12, "ELECTRIC": 13,
            "PSYCHIC": 14, "ICE": 15, "DRAGON": 16, "DARK": 17,
        }
        for name, type_id in original.items():
            self.assertEqual(self.ids[name], type_id, name)
        self.assertEqual(self.ids["LIGHT"], 18)
        self.assertEqual(self.ids["SOUND"], 19)
        self.assertEqual(self.ids["COSMIC"], 20)
        self.assertEqual(self.spec["number_of_mon_types"], 21)  # includes reserved Mystery slot

    def test_complete_twenty_by_twenty_matrix(self):
        self.assertEqual(set(self.matrix), set(self.order))
        for attacker in self.order:
            self.assertEqual(len(self.matrix[attacker]), 20, attacker)
            self.assertTrue(all(value in (0, 0.5, 1, 2) for value in self.matrix[attacker]))

    def test_gen_three_regressions(self):
        chart = self.matrix
        self.assertEqual(chart["ELECTRIC"][self.order.index("GROUND")], 0)
        self.assertEqual(chart["FIGHTING"][self.order.index("GHOST")], 0)
        self.assertEqual(chart["PSYCHIC"][self.order.index("DARK")], 0)
        self.assertEqual(chart["FIRE"][self.order.index("GRASS")], 2)
        self.assertEqual(chart["WATER"][self.order.index("FIRE")], 2)
        self.assertEqual(chart["GHOST"][self.order.index("STEEL")], 0.5)
        self.assertEqual(chart["DARK"][self.order.index("STEEL")], 0.5)

    def test_new_type_rules(self):
        c = self.matrix
        idx = {name: i for i, name in enumerate(self.order)}
        get = lambda a, d: c[a][idx[d]]
        self.assertEqual(get("LIGHT", "DARK"), 2)
        self.assertEqual(get("LIGHT", "GHOST"), 2)
        self.assertEqual(get("LIGHT", "STEEL"), 0.5)
        self.assertEqual(get("LIGHT", "COSMIC"), 0.5)
        self.assertEqual(get("SOUND", "WATER"), 2)
        self.assertEqual(get("SOUND", "FLYING"), 2)
        self.assertEqual(get("SOUND", "ELECTRIC"), 0.5)
        self.assertEqual(get("SOUND", "STEEL"), 0.5)
        self.assertEqual(get("COSMIC", "LIGHT"), 2)
        self.assertEqual(get("COSMIC", "DRAGON"), 2)
        self.assertEqual(get("COSMIC", "DARK"), 0.5)
        self.assertEqual(get("COSMIC", "GHOST"), 0.5)

    def test_new_type_table_has_twenty_two_non_neutral_pairs(self):
        entries = self.spec["new_type_interactions"]
        self.assertEqual(len(entries), 22)
        pairs = {(item["attacking"], item["defending"]) for item in entries}
        self.assertEqual(len(pairs), 22)
        new = {"LIGHT", "SOUND", "COSMIC"}
        self.assertTrue(all(a in new or d in new for a, d in pairs))
        for item in entries:
            self.assertEqual(
                self.matrix[item["attacking"]][self.order.index(item["defending"])],
                item["multiplier"],
            )


if __name__ == "__main__":
    unittest.main()

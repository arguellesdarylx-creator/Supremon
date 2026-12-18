import json
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS_DIR))
import apply_supremon_types as patcher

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
        idx = {name: i for i, name in enumerate(self.order)}
        self.assertEqual(chart["ELECTRIC"][idx["GROUND"]], 0)
        self.assertEqual(chart["FIGHTING"][idx["GHOST"]], 0)
        self.assertEqual(chart["PSYCHIC"][idx["DARK"]], 0)
        self.assertEqual(chart["FIRE"][idx["GRASS"]], 2)
        self.assertEqual(chart["WATER"][idx["FIRE"]], 2)
        self.assertEqual(chart["GHOST"][idx["STEEL"]], 0.5)
        self.assertEqual(chart["DARK"][idx["STEEL"]], 0.5)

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

    def _make_source_fixture(self, root):
        sources = {
            "include/constants/pokemon.h": (
                "#define TYPE_DARK           17\n"
                "#define NUMBER_OF_MON_TYPES 18\n"
            ),
            "src/battle_main.c": (
                "const u8 gTypeEffectiveness[336] =\n"
                "{\n"
                "    TYPE_FIGHTING, TYPE_GHOST, TYPE_MUL_NO_EFFECT,\n"
                "    TYPE_ENDTABLE, TYPE_ENDTABLE, TYPE_MUL_NO_EFFECT\n"
                "};\n\n"
                "const u8 gTypeNames[NUMBER_OF_MON_TYPES][TYPE_NAME_LENGTH + 1] =\n"
                "{\n"
                '    [TYPE_DARK] = _("DARK"),\n'
                "};\n"
            ),
            "include/battle_main.h": "extern const u8 gTypeEffectiveness[336];\n",
            "src/battle_message.c": (
                "static const u8 *const sATypeMove_Table[NUMBER_OF_MON_TYPES] =\n"
                "{\n"
                "    [TYPE_DARK]     = gText_ADarkMove\n"
                "};\n"
            ),
            "src/data/union_room.h": (
                "static const struct ListMenuItem sListMenuItems_TypeNames[NUMBER_OF_MON_TYPES] = {\n"
                "    { gText_UR_Exit,             NUMBER_OF_MON_TYPES }\n"
                "};\n"
            ),
            "src/list_menu.c": (
                "static const struct MoveMenuInfoIcon sMenuInfoIcons[] =\n"
                "{\n"
                "    [TYPE_DARK + 1]     = { 32, 12, 0x8C },\n"
                "};\n"
            ),
            "src/tm_case.c": (
                "static const u16 sTMSpritePaletteOffsetByType[NUMBER_OF_MON_TYPES] = {\n"
                "    [TYPE_DARK]     = 0x0f0,\n"
                "    [TYPE_DRAGON]   = 0x100\n"
                "};\n"
                "static void LoadDiscTypePalettes(void)\n"
                "{\n"
                "    struct SpritePalette spritePalette;\n"
                "    sTMSpritePaletteBuffer = Alloc(NUM_DISC_COLORS * sizeof(u16));\n"
                "    LZDecompressWram(gTMCaseDiscTypes1_Pal, sTMSpritePaletteBuffer);\n"
                "    LZDecompressWram(gTMCaseDiscTypes2_Pal, sTMSpritePaletteBuffer + 0x100); // Decompress the rest (Only 17 total, this is just Dragon type)\n"
                "    spritePalette.data = sTMSpritePaletteBuffer + NUM_DISC_COLORS;\n"
                "}\n"
            ),
        }
        for relative, content in sources.items():
            destination = root / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(content, encoding="utf-8")
        return sources

    def test_patcher_generates_all_expected_changes_without_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            originals = self._make_source_fixture(root)
            changes = patcher.build_changes(root, self.spec)

            battle = changes[root / "src/battle_main.c"]
            self.assertIn("gTypeEffectiveness[402]", battle)
            self.assertIn('[TYPE_LIGHT] = _("LIGHT")', battle)
            self.assertIn("TYPE_LIGHT, TYPE_DARK, TYPE_MUL_SUPER_EFFECTIVE", battle)
            self.assertEqual(battle.count("TYPE_ENDTABLE, TYPE_ENDTABLE"), 1)
            self.assertIn("extern const u8 gTypeEffectiveness[402];", changes[root / "include/battle_main.h"])
            self.assertIn("sText_ALightMove", changes[root / "src/battle_message.c"])
            self.assertIn("TYPE_COSMIC", changes[root / "src/data/union_room.h"])
            list_menu = changes[root / "src/list_menu.c"]
            self.assertIn("[TYPE_LIGHT + 1]    = { 32, 12, 0x04 }", list_menu)
            self.assertIn("[TYPE_SOUND + 1]    = { 32, 12, 0x08 }", list_menu)
            self.assertIn("[TYPE_COSMIC + 1]   = { 32, 12, 0x0C }", list_menu)
            tm_case = changes[root / "src/tm_case.c"]
            self.assertIn("[TYPE_LIGHT]    = 0x110", tm_case)
            self.assertIn("[TYPE_SOUND]    = 0x120", tm_case)
            self.assertIn("[TYPE_COSMIC]   = 0x130", tm_case)
            self.assertIn("CpuCopy16(sSupremonTypeDiscPalettes", tm_case)
            self.assertEqual(tm_case.count("static const u16 sSupremonTypeDiscPalettes[3][16]"), 1)
            for relative, original in originals.items():
                self.assertEqual((root / relative).read_text(encoding="utf-8"), original)

    def test_patcher_refuses_unrecognised_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                patcher.build_changes(Path(tmp), self.spec)

    def test_rendered_c_table_entry_count_matches_size(self):
        entries = patcher.render_engine_entries(self.spec)
        self.assertEqual(len(entries.splitlines()), 22)
        self.assertEqual(patcher.NEW_TABLE_SIZE - patcher.OLD_TABLE_SIZE, len(entries.splitlines()) * 3)


if __name__ == "__main__":
    unittest.main()

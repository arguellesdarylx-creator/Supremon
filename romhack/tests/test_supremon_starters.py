import sys
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS_DIR))
import apply_supremon_starters as starters


class SupremonStarterPatchTests(unittest.TestCase):
    def test_seventeen_starter_and_route_species_are_complete_and_unique(self):
        self.assertEqual(len(starters.SPECIES), 17)
        names = [item["name"] for item in starters.SPECIES.values()]
        self.assertEqual(len(set(names)), 17)
        self.assertEqual(
            names[:9],
            ["FERNKIT", "THORNYR", "SYLVARCH", "BRASALYN", "CINDRAKE",
             "PYRODRAKE", "TIDERIN", "RILLUME", "THALASSENT"],
        )
        self.assertEqual(
            names[9:],
            ["PEBBLIT", "GRITUSK", "PINWING", "GUSTERN", "GALEHART",
             "CHIRPUP", "CRESCOON", "HARMONWING"],
        )

    def test_species_info_stats_types_and_body_colors_transform(self):
        entries = []
        for key, info in starters.SPECIES.items():
            fields = [
                ".baseHP = 1,", ".baseAttack = 1,", ".baseDefense = 1,",
                ".baseSpeed = 1,", ".baseSpAttack = 1,", ".baseSpDefense = 1,",
                ".types = {TYPE_NORMAL, TYPE_NORMAL},",
                ".bodyColor = BODY_COLOR_BLACK,",
            ]
            entries.append(f"    [SPECIES_{key}] =\n    {{\n        " + "\n        ".join(fields) + "\n    },")
        transformed = starters.transform_species_info("const struct SpeciesInfo gSpeciesInfo[] = {\n" + "\n".join(entries) + "\n};")
        for key, info in starters.SPECIES.items():
            block = transformed.split(f"[SPECIES_{key}] =")[1].split("\n    },", 1)[0]
            for field, value in zip(starters.STAT_FIELDS, info["stats"]):
                self.assertIn(f".{field} = {value},", block)
            self.assertIn(f".types = {{{info['types'][0]}, {info['types'][1]}}},", block)
            self.assertIn(f".bodyColor = {info['body']},", block)

    def test_species_names_transform_without_changing_internal_species_ids(self):
        source = "\n".join(
            f'    [SPECIES_{key}] = _("{key}"),'
            for key in starters.SPECIES
        )
        transformed = starters.transform_species_names(source)
        for key, info in starters.SPECIES.items():
            self.assertIn(f'[SPECIES_{key}] = _("{info["name"]}"),', transformed)
        self.assertIn("[SPECIES_BULBASAUR]", transformed)

    def test_dex_entries_and_both_pokedex_texts_transform(self):
        dex_source = "\n".join(
            f'    [NATIONAL_DEX_{key}] =\n    {{\n'
            f'        .categoryName = _("OLD"),\n        .height = 1,\n        .weight = 2,\n'
            f'        .description = g{key.title()}PokedexText,\n    }},'
            for key in starters.SPECIES
        )
        transformed_dex = starters.transform_pokedex_entries(dex_source)
        for key, info in starters.SPECIES.items():
            block = transformed_dex.split(f"[NATIONAL_DEX_{key}] =")[1].split("\n    },", 1)[0]
            self.assertIn(f'.categoryName = _("{info["category"]}"),', block)
            self.assertIn(f".height = {info['height']},", block)
            self.assertIn(f".weight = {info['weight']},", block)

        text_source = "\n".join(
            f'const u8 g{key.title()}PokedexText[] = _("old entry");'
            for key in starters.SPECIES
        )
        transformed_text = starters.transform_pokedex_text(text_source)
        for info in starters.SPECIES.values():
            self.assertIn(info["description"][0], transformed_text)
        self.assertNotIn('"old entry"', transformed_text)

    def test_battle_coordinates_expand_to_full_64_by_64_canvas(self):
        for key in starters.SPECIES:
            source = (
                f"    [SPECIES_{key}] =\n    {{\n"
                "        .size = MON_COORDS_SIZE(40, 32),\n"
                "        .y_offset = 16,\n"
                "    },\n"
            )
            transformed = starters.transform_coordinates(source, key, "test")
            self.assertIn(".size = MON_COORDS_SIZE(64, 64),", transformed)
            self.assertIn(".y_offset = 0,", transformed)

    def test_only_string_literals_are_rebranded(self):
        source = (
            '    .string "OAK: BULBASAUR is at Pallet Town.\\n"\n'
            '    setvar PLAYER_STARTER_SPECIES, SPECIES_BULBASAUR\n'
        )
        transformed = starters.replace_text_literals(source)
        self.assertIn('setvar PLAYER_STARTER_SPECIES, SPECIES_BULBASAUR', transformed)
        self.assertIn("FERNKIT", transformed)
        self.assertIn("ARIA", transformed)
        self.assertIn("Lumen Town", transformed)


if __name__ == "__main__":
    unittest.main()

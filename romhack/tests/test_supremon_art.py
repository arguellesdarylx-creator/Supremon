import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

TOOLS_DIR = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS_DIR))
import generate_supremon_starter_art as art


class SupremonAssetTests(unittest.TestCase):
    def _prepare_checkout(self, root: Path):
        interface = root / "graphics" / "interface"
        interface.mkdir(parents=True)
        Image.new("RGBA", (128, 128), (0, 0, 0, 0)).save(interface / "menu_info.png")
        colors = ["JASC-PAL", "0100", "16"]
        for i in range(16):
            colors.append(f"{min(255, i * 15)} {min(255, 255 - i * 10)} {min(255, i * 9)}")
        (interface / "pokemon_types.pal").write_text("\n".join(colors) + "\n", encoding="ascii")

        graphics = root / "graphics" / "pokemon"
        for folder, _name, _palette, _stage, _drawer in art.SPECIES:
            (graphics / folder).mkdir(parents=True)

    def test_generator_creates_all_seventeen_species_asset_sets(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self._prepare_checkout(root)
            art.generate(root)

            self.assertEqual(len(art.SPECIES), 17)
            for folder, _name, _palette, _stage, _drawer in art.SPECIES:
                species = root / "graphics" / "pokemon" / folder
                for name, dimensions in (
                    ("front.png", (64, 64)),
                    ("back.png", (64, 64)),
                    ("icon.png", (32, 64)),
                    ("footprint.png", (16, 16)),
                ):
                    with Image.open(species / name) as image:
                        self.assertEqual(image.size, dimensions, f"{folder}/{name}")
                for name in ("normal.pal", "shiny.pal"):
                    palette = (species / name).read_text(encoding="ascii").splitlines()
                    self.assertEqual(palette[0], "JASC-PAL")
                    self.assertEqual(palette[2], "16")
                    self.assertEqual(len(palette[3:]), 16)

    def test_type_badges_keep_background_transparent_and_fit_sheet(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self._prepare_checkout(root)
            art.draw_custom_type_icons(root)
            sheet = root / "graphics" / "interface" / "menu_info.png"
            with Image.open(sheet) as image:
                self.assertEqual(image.size, (128, 128))
                self.assertEqual(image.mode, "RGBA")
                self.assertEqual(image.getpixel((0, 40))[3], 0)
                self.assertEqual(image.getpixel((40, 5))[3], 255)

    def test_custom_icon_glyphs_cover_every_new_type_name(self):
        source = (TOOLS_DIR / "generate_supremon_starter_art.py").read_text(encoding="utf-8")
        for glyph in ('"L":', '"I":', '"G":', '"H":', '"T":', '"S":', '"O":', '"U":', '"N":', '"D":', '"C":', '"M":'):
            self.assertIn(glyph, source)


if __name__ == "__main__":
    unittest.main()

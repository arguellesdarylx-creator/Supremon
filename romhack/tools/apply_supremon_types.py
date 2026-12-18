#!/usr/bin/env python3
"""Apply the first Supremon 20-type engine slice to a clean pret/pokefirered checkout."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

NEW_TYPES = ("LIGHT", "SOUND", "COSMIC")
EXPECTED_TYPE_COUNT = 21  # 20 playable types plus FireRed's reserved TYPE_MYSTERY slot
OLD_TABLE_SIZE = 336
NEW_TABLE_SIZE = 402  # 22 new matchup triples = 66 additional bytes


def load_spec() -> dict:
    return json.loads((Path(__file__).resolve().parents[1] / "data" / "type_system.json").read_text(encoding="utf-8"))


def replace_exactly_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise ValueError(f"{label}: expected exactly one source anchor, found {count}; no files have been written")
    return text.replace(old, new, 1)


def render_engine_entries(spec: dict) -> str:
    macro = {2: "TYPE_MUL_SUPER_EFFECTIVE", 0.5: "TYPE_MUL_NOT_EFFECTIVE", 0: "TYPE_MUL_NO_EFFECT"}
    lines: List[str] = []
    for entry in spec["new_type_interactions"]:
        mult = entry["multiplier"]
        if mult not in macro:
            raise ValueError(f"Unsupported effectiveness multiplier: {mult!r}")
        lines.append(f'    TYPE_{entry["attacking"]}, TYPE_{entry["defending"]}, {macro[mult]},')
    return "\n".join(lines)


SUPREMON_TM_PALETTES = r"""static const u16 sSupremonTypeDiscPalettes[3][16] =
{
    { // Light: warm gold and ivory
        RGB(0, 0, 0), RGB(5, 4, 1), RGB(31, 30, 15), RGB(31, 26, 5),
        RGB(27, 19, 3), RGB(22, 14, 2), RGB(15, 10, 2), RGB(10, 7, 2),
        RGB(31, 31, 27), RGB(24, 22, 14), RGB(18, 15, 8), RGB(8, 8, 10),
        RGB(28, 21, 7), RGB(20, 13, 3), RGB(31, 26, 15), RGB(13, 11, 7),
    },
    { // Sound: electric cyan and deep blue
        RGB(0, 0, 0), RGB(1, 2, 8), RGB(3, 8, 20), RGB(0, 20, 28),
        RGB(5, 28, 31), RGB(15, 31, 27), RGB(4, 15, 30), RGB(8, 9, 20),
        RGB(24, 9, 29), RGB(31, 18, 31), RGB(15, 20, 29), RGB(5, 6, 15),
        RGB(14, 26, 31), RGB(24, 29, 31), RGB(8, 19, 24), RGB(31, 31, 31),
    },
    { // Cosmic: nebula violet and star white
        RGB(0, 0, 0), RGB(2, 1, 8), RGB(8, 4, 20), RGB(13, 7, 29),
        RGB(22, 12, 31), RGB(31, 22, 28), RGB(26, 10, 22), RGB(18, 5, 31),
        RGB(10, 11, 24), RGB(5, 6, 17), RGB(12, 17, 31), RGB(23, 19, 31),
        RGB(31, 31, 31), RGB(11, 28, 31), RGB(20, 25, 31), RGB(25, 14, 31),
    },
};
"""

def build_changes(root: Path, spec: dict) -> Dict[Path, str]:
    paths = {
        "constants": root / "include/constants/pokemon.h",
        "battle": root / "src/battle_main.c",
        "battle_header": root / "include/battle_main.h",
        "battle_messages": root / "src/battle_message.c",
        "union_room": root / "src/data/union_room.h",
        "tm_case": root / "src/tm_case.c",
        "list_menu": root / "src/list_menu.c",
    }
    missing = [str(p) for p in paths.values() if not p.is_file()]
    if missing:
        raise ValueError("Not a recognisable pret/pokefirered checkout. Missing: " + ", ".join(missing))

    originals = {key: path.read_text(encoding="utf-8") for key, path in paths.items()}
    if "TYPE_LIGHT" in originals["constants"]:
        raise ValueError("TYPE_LIGHT already exists. This checkout looks patched or custom; inspect it instead of applying a blind second patch.")
    if "#define NUMBER_OF_MON_TYPES 18" not in originals["constants"]:
        raise ValueError("Expected the unmodified FireRed NUMBER_OF_MON_TYPES 18 definition.")

    changed: Dict[str, str] = {}
    changed["constants"] = replace_exactly_once(
        originals["constants"],
        "#define TYPE_DARK           17\n#define NUMBER_OF_MON_TYPES 18",
        "#define TYPE_DARK           17\n#define TYPE_LIGHT          18\n#define TYPE_SOUND          19\n#define TYPE_COSMIC         20\n#define NUMBER_OF_MON_TYPES 21",
        "include/constants/pokemon.h type IDs",
    )

    matchup_entries = render_engine_entries(spec)
    sentinel = "    TYPE_ENDTABLE, TYPE_ENDTABLE, TYPE_MUL_NO_EFFECT\n};"
    battle = replace_exactly_once(
        originals["battle"],
        f"const u8 gTypeEffectiveness[{OLD_TABLE_SIZE}] =",
        f"const u8 gTypeEffectiveness[{NEW_TABLE_SIZE}] =",
        "src/battle_main.c effectiveness table size",
    )
    battle = replace_exactly_once(
        battle,
        sentinel,
        matchup_entries + "\n" + sentinel,
        "src/battle_main.c effectiveness table sentinel",
    )
    dark_name = '    [TYPE_DARK] = _("DARK"),'
    battle = replace_exactly_once(
        battle,
        dark_name,
        dark_name + '\n    [TYPE_LIGHT] = _("LIGHT"),\n    [TYPE_SOUND] = _("SOUND"),\n    [TYPE_COSMIC] = _("COSMIC"),',
        "src/battle_main.c type display names",
    )
    changed["battle"] = battle

    changed["battle_header"] = replace_exactly_once(
        originals["battle_header"],
        f"extern const u8 gTypeEffectiveness[{OLD_TABLE_SIZE}];",
        f"extern const u8 gTypeEffectiveness[{NEW_TABLE_SIZE}];",
        "include/battle_main.h effectiveness declaration",
    )

    messages = originals["battle_messages"]
    table_anchor = "static const u8 *const sATypeMove_Table[NUMBER_OF_MON_TYPES] =\n{"
    phrase_defs = (
        'static const u8 sText_ALightMove[] = _("a LIGHT move");\n'
        'static const u8 sText_ASoundMove[] = _("a SOUND move");\n'
        'static const u8 sText_ACosmicMove[] = _("a COSMIC move");\n\n'
    )
    messages = replace_exactly_once(messages, table_anchor, phrase_defs + table_anchor, "src/battle_message.c move-phrase table")
    dark_phrase = "    [TYPE_DARK]     = gText_ADarkMove\n};"
    messages = replace_exactly_once(
        messages,
        dark_phrase,
        "    [TYPE_DARK]     = gText_ADarkMove,\n"
        "    [TYPE_LIGHT]    = sText_ALightMove,\n"
        "    [TYPE_SOUND]    = sText_ASoundMove,\n"
        "    [TYPE_COSMIC]   = sText_ACosmicMove\n};",
        "src/battle_message.c type move phrases",
    )
    changed["battle_messages"] = messages

    exit_line = "    { gText_UR_Exit,             NUMBER_OF_MON_TYPES }"
    added_picker_types = (
        "    { gTypeNames[TYPE_LIGHT],   TYPE_LIGHT          },\n"
        "    { gTypeNames[TYPE_SOUND],   TYPE_SOUND          },\n"
        "    { gTypeNames[TYPE_COSMIC],  TYPE_COSMIC         },\n"
    )
    changed["union_room"] = replace_exactly_once(
        originals["union_room"],
        exit_line,
        added_picker_types + exit_line,
        "src/data/union_room.h type picker",
    )

    list_menu = replace_exactly_once(
        originals["list_menu"],
        "    [TYPE_DARK + 1]     = { 32, 12, 0x8C },",
        "    [TYPE_DARK + 1]     = { 32, 12, 0x8C },\n"
        "    [TYPE_LIGHT + 1]    = { 32, 12, 0x04 },\n"
        "    [TYPE_SOUND + 1]    = { 32, 12, 0x08 },\n"
        "    [TYPE_COSMIC + 1]   = { 32, 12, 0x0C },",
        "src/list_menu.c custom type icon descriptors",
    )
    changed["list_menu"] = list_menu


    tm_case = originals["tm_case"]
    tm_case = replace_exactly_once(
        tm_case,
        "    [TYPE_DRAGON]   = 0x100\n};",
        "    [TYPE_DRAGON]   = 0x100,\n    [TYPE_LIGHT]    = 0x110,\n    [TYPE_SOUND]    = 0x120,\n    [TYPE_COSMIC]   = 0x130\n};",
        "src/tm_case.c disc palette offsets",
    )
    tm_case = replace_exactly_once(
        tm_case,
        "static void LoadDiscTypePalettes(void)\n{",
        SUPREMON_TM_PALETTES + "static void LoadDiscTypePalettes(void)\n{",
        "src/tm_case.c custom palette definitions",
    )
    tm_case = replace_exactly_once(
        tm_case,
        "    LZDecompressWram(gTMCaseDiscTypes2_Pal, sTMSpritePaletteBuffer + 0x100); // Decompress the rest (Only 17 total, this is just Dragon type)\n    spritePalette.data = sTMSpritePaletteBuffer + NUM_DISC_COLORS;",
        "    LZDecompressWram(gTMCaseDiscTypes2_Pal, sTMSpritePaletteBuffer + 0x100); // Decompress the rest (Only 17 total, this is just Dragon type)\n    // Mystery has no disc. The three Supremon palettes fill the final 48 colors.\n    CpuCopy16(sSupremonTypeDiscPalettes, sTMSpritePaletteBuffer + 0x110, sizeof(sSupremonTypeDiscPalettes));\n    spritePalette.data = sTMSpritePaletteBuffer + NUM_DISC_COLORS;",
        "src/tm_case.c custom palette copy",
    )
    changed["tm_case"] = tm_case

    # Validate all targets before writing any file.
    if len(spec["new_type_interactions"]) != NEW_TABLE_SIZE // 3 - OLD_TABLE_SIZE // 3:
        raise ValueError("The matchup table size does not match the declared engine array size.")
    new_paths = {paths[key]: content for key, content in changed.items()}
    return new_paths


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("decomp_checkout", type=Path, help="path to a clean pret/pokefirered checkout")
    args = parser.parse_args()
    root = args.decomp_checkout.resolve()
    spec = load_spec()
    try:
        changes = build_changes(root, spec)
    except (OSError, ValueError, KeyError) as exc:
        print(f"Supremon type patch aborted: {exc}", file=sys.stderr)
        return 2

    # All checks are complete. Only now do writes begin.
    for path, content in changes.items():
        path.write_text(content, encoding="utf-8", newline="\n")
        print(f"patched {path.relative_to(root)}")
    print("Supremon type slice applied. Run pret's build and emulator tests before treating it as playable.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

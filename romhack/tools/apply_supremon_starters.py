#!/usr/bin/env python3
"""Apply the first Supremon starter + Lumen Town scaffold to a FireRed decomp checkout."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict

SPECIES = {
    "BULBASAUR": {
        "name": "FERNKIT", "stats": [45, 49, 49, 45, 65, 65], "types": ("TYPE_GRASS", "TYPE_GRASS"),
        "body": "BODY_COLOR_GREEN", "category": "LEAF FOX", "height": 4, "weight": 55,
        "description": ["A seed glows beneath the leaf ears on its", "head. It stores sunlight to keep the seed", "warm on cold nights."],
    },
    "IVYSAUR": {
        "name": "THORNYR", "stats": [60, 62, 63, 60, 80, 80], "types": ("TYPE_GRASS", "TYPE_GRASS"),
        "body": "BODY_COLOR_GREEN", "category": "THORN", "height": 10, "weight": 260,
        "description": ["Its woody crest hardens as it grows.", "It protects young groves by striking", "intruders with thorny branches."],
    },
    "VENUSAUR": {
        "name": "SYLVARCH", "stats": [80, 82, 83, 80, 100, 100], "types": ("TYPE_GRASS", "TYPE_LIGHT"),
        "body": "BODY_COLOR_GREEN", "category": "LIGHT GUARD", "height": 19, "weight": 810,
        "description": ["It gathers light through its antlers.", "At dawn, a calm radiance spreads from", "its mane and restores tired plants."],
    },
    "CHARMANDER": {
        "name": "BRASALYN", "stats": [42, 52, 43, 65, 60, 50], "types": ("TYPE_FIRE", "TYPE_FIRE"),
        "body": "BODY_COLOR_RED", "category": "EMBER NEWT", "height": 5, "weight": 95,
        "description": ["A hot ember glows under its throat.", "Its tail flame flickers faster whenever", "it is eager to sprint or battle."],
    },
    "CHARMELEON": {
        "name": "CINDRAKE", "stats": [58, 64, 58, 80, 80, 65], "types": ("TYPE_FIRE", "TYPE_FIRE"),
        "body": "BODY_COLOR_RED", "category": "COAL LIZARD", "height": 12, "weight": 335,
        "description": ["Charcoal plates cover its shoulders.", "It vents sparks through its dorsal fins", "to turn sharply at high speed."],
    },
    "CHARIZARD": {
        "name": "PYRODRAKE", "stats": [78, 84, 78, 100, 109, 85], "types": ("TYPE_FIRE", "TYPE_DRAGON"),
        "body": "BODY_COLOR_RED", "category": "INFERNO WYRM", "height": 18, "weight": 870,
        "description": ["It rides warm updrafts on blazing fins.", "Its tail flame burns blue when it uses", "its strongest dragon techniques."],
    },
    "SQUIRTLE": {
        "name": "TIDERIN", "stats": [44, 48, 65, 43, 50, 64], "types": ("TYPE_WATER", "TYPE_WATER"),
        "body": "BODY_COLOR_BLUE", "category": "RIVER CUB", "height": 4, "weight": 70,
        "description": ["Its fin-whiskers sense ripples in the", "water. It follows gentle currents to", "find safe riverside nests."],
    },
    "WARTORTLE": {
        "name": "RILLUME", "stats": [59, 63, 80, 58, 65, 80], "types": ("TYPE_WATER", "TYPE_WATER"),
        "body": "BODY_COLOR_BLUE", "category": "TIDE OTTER", "height": 9, "weight": 240,
        "description": ["Its collar fin channels flowing water.", "It can make a clean spiral wave with", "a single sweep of its tail."],
    },
    "BLASTOISE": {
        "name": "THALASSENT", "stats": [79, 83, 100, 60, 90, 115], "types": ("TYPE_WATER", "TYPE_SOUND"),
        "body": "BODY_COLOR_BLUE", "category": "SONIC WYRM", "height": 20, "weight": 960,
        "description": ["Its broad fins pulse in steady rhythm.", "The waves they create can calm rough", "seas or scatter a charging foe."],
    },
}
STAT_FIELDS = ("baseHP", "baseAttack", "baseDefense", "baseSpeed", "baseSpAttack", "baseSpDefense")
LAB_PREFIX_OLD = "PalletTown_ProfessorOaksLab"
LAB_PREFIX_NEW = "LumenTown_ResearchLab"


def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise ValueError(f"{label}: expected one exact anchor; found {count}")
    return text.replace(old, new, 1)


def replace_field(body: str, pattern: str, replacement: str, label: str) -> str:
    out, count = re.subn(pattern, replacement, body, count=1, flags=re.MULTILINE)
    if count != 1:
        raise ValueError(f"{label}: expected one field; found {count}")
    return out


def transform_designated_entry(text: str, key: str, body_transform, label: str, key_prefix: str = "SPECIES") -> str:
    key_expr = re.escape(key)
    pattern = re.compile(
        rf"(?ms)(^[ \t]*\[{key_prefix}_{key_expr}\][ \t]*=[ \t]*\n?[ \t]*\{{\n)(.*?)(^[ \t]*\}},)",
    )
    matches = list(pattern.finditer(text))
    if len(matches) != 1:
        raise ValueError(f"{label}/{key}: expected one entry; found {len(matches)}")
    match = matches[0]
    body = body_transform(match.group(2))
    return text[:match.start(2)] + body + text[match.end(2):]


def transform_species_info(text: str) -> str:
    for key, info in SPECIES.items():
        def change(body: str, info=info, key=key) -> str:
            for field, value in zip(STAT_FIELDS, info["stats"]):
                body = replace_field(body, rf"^([ \t]*\.{field}[ \t]*=[ \t]*)\d+([ \t]*,)", rf"\g<1>{value}\g<2>", f"{key}.{field}")
            body = replace_field(body, r"^([ \t]*\.types[ \t]*=[ \t]*)\{[^}]*\}(,)", rf"\g<1>{{{info['types'][0]}, {info['types'][1]}}}\g<2>", f"{key}.types")
            body = replace_field(body, r"^([ \t]*\.bodyColor[ \t]*=[ \t]*)BODY_COLOR_[A-Z]+([ \t]*,)", rf"\g<1>{info['body']}\g<2>", f"{key}.bodyColor")
            return body
        text = transform_designated_entry(text, key, change, "species_info")
    return text


def transform_species_names(text: str) -> str:
    for key, info in SPECIES.items():
        pattern = re.compile(rf'(^[ \t]*\[SPECIES_{key}\][ \t]*=[ \t]*)_\("[^"]*"\),$', re.MULTILINE)
        text, count = pattern.subn(rf'\g<1>_("{info["name"]}"),', text, count=1)
        if count != 1:
            raise ValueError(f"species_names/{key}: expected one name; found {count}")
    return text


def c_desc(lines: list[str]) -> str:
    return "_(\n" + "\n".join(f'    "{line.replace(chr(34), chr(92)+chr(34))}\\n"' for line in lines[:-1]) + "\n" + f'    "{lines[-1]}");'


def transform_pokedex_text(text: str) -> str:
    for key, info in SPECIES.items():
        symbol = f"g{key.title()}PokedexText"
        pattern = re.compile(rf"const u8 {re.escape(symbol)}\[\] = _\(.*?\);", re.DOTALL)
        replacement = f"const u8 {symbol}[] = {c_desc(info['description'])}"
        text, count = pattern.subn(lambda _: replacement, text, count=1)
        if count != 1:
            raise ValueError(f"pokedex_text/{key}: expected one description; found {count}")
    return text


def transform_pokedex_entries(text: str) -> str:
    for key, info in SPECIES.items():
        def change(body: str, info=info, key=key) -> str:
            body = replace_field(body, r'^([ \t]*\.categoryName[ \t]*=[ \t]*)_\("[^"]*"\)(,)', rf'\g<1>_("{info["category"]}")\g<2>', f"{key}.categoryName")
            body = replace_field(body, r"^([ \t]*\.height[ \t]*=[ \t]*)\d+([ \t]*,)", rf"\g<1>{info['height']}\g<2>", f"{key}.height")
            body = replace_field(body, r"^([ \t]*\.weight[ \t]*=[ \t]*)\d+([ \t]*,)", rf"\g<1>{info['weight']}\g<2>", f"{key}.weight")
            return body
        text = transform_designated_entry(text, key, change, "pokedex_entries", key_prefix="NATIONAL_DEX")
    return text


def transform_coordinates(text: str, key: str, label: str) -> str:
    pattern = re.compile(rf"(?ms)(^[ \t]*\[SPECIES_{key}\][ \t]*=[ \t]*\n?[ \t]*\{{\n)(.*?)(^[ \t]*\}},)")
    matches = list(pattern.finditer(text))
    if len(matches) != 1:
        raise ValueError(f"{label}/{key}: expected one coordinates entry; found {len(matches)}")
    match = matches[0]
    body = replace_field(match.group(2), r"^([ \t]*\.size[ \t]*=[ \t]*)MON_COORDS_SIZE\(\d+, \d+\)(,)", r"\g<1>MON_COORDS_SIZE(64, 64)\g<2>", f"{label}/{key}.size")
    body = replace_field(body, r"^([ \t]*\.y_offset[ \t]*=[ \t]*)-?\d+([ \t]*,)", r"\g<1>0\g<2>", f"{label}/{key}.y_offset")
    return text[:match.start(2)] + body + text[match.end(2):]


def replace_text_literals(text: str) -> str:
    replacements = [
        ("BULBASAUR", "FERNKIT"), ("IVYSAUR", "THORNYR"), ("VENUSAUR", "SYLVARCH"),
        ("CHARMANDER", "BRASALYN"), ("CHARMELEON", "CINDRAKE"), ("CHARIZARD", "PYRODRAKE"),
        ("SQUIRTLE", "TIDERIN"), ("WARTORTLE", "RILLUME"), ("BLASTOISE", "THALASSENT"),
        ("Bulbasaur", "Fernkit"), ("Ivysaur", "Thornyr"), ("Venusaur", "Sylvarch"),
        ("Charmander", "Brasalyn"), ("Charmeleon", "Cindrake"), ("Charizard", "Pyrodrake"),
        ("Squirtle", "Tiderin"), ("Wartortle", "Rillume"), ("Blastoise", "Thalassent"),
        ("OAK", "ARIA"), ("Oak", "Aria"), ("oak", "aria"),
        ("PALLET TOWN", "LUMEN TOWN"), ("Pallet Town", "Lumen Town"), ("pallet town", "lumen town"),
    ]
    # Only edit quoted assembly text, never symbols, constants, or script commands.
    def swap(match):
        value = match.group(2)
        for old, new in replacements:
            value = value.replace(old, new)
        return match.group(1) + value + match.group(3)
    return re.sub(r'(^[ \t]*\.string[ \t]+")([^"]*)(")', swap, text, flags=re.MULTILINE)


def rename_script_references(value):
    if isinstance(value, str):
        return value.replace(LAB_PREFIX_OLD, LAB_PREFIX_NEW)
    if isinstance(value, list):
        return [rename_script_references(item) for item in value]
    if isinstance(value, dict):
        return {key: rename_script_references(item) for key, item in value.items()}
    return value


def pretty_json(data: dict) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def build_changes(root: Path) -> tuple[dict[Path, str], list[tuple[Path, Path]]]:
    source_paths = [
        "src/new_game.c", "include/constants/vars.h", "src/data/pokemon/species_info.h",
        "src/data/text/species_names.h", "src/data/pokemon/evolution.h",
        "src/data/pokemon/pokedex_entries.h", "src/data/pokemon/pokedex_text_fr.h",
        "src/data/pokemon/pokedex_text_lg.h", "src/data/pokemon_graphics/front_pic_coordinates.h",
        "src/data/pokemon_graphics/back_pic_coordinates.h", "data/event_scripts.s",
        "data/maps/map_groups.json", "data/layouts/layouts.json",
        "data/maps/PalletTown/map.json", "data/maps/Route1/map.json",
        f"data/maps/{LAB_PREFIX_OLD}/map.json", f"data/maps/{LAB_PREFIX_OLD}/scripts.inc",
        f"data/maps/{LAB_PREFIX_OLD}/text.inc",
    ]
    missing = [p for p in source_paths if not (root / p).is_file()]
    if missing:
        raise ValueError("Not a complete pret/pokefirered checkout; missing: " + ", ".join(missing))
    if (root / "data/maps/LumenTown/map.json").exists() or (root / "data/maps/AmberwayRoute/map.json").exists() or (root / "data/maps/LumenTown_ResearchLab/map.json").exists():
        raise ValueError("Lumen Town scaffold already exists; refusing to overwrite a prior or partial patch.")

    layout_sources = {
        "LumenTown": ("PalletTown", "LAYOUT_PALLET_TOWN", "LAYOUT_LUMEN_TOWN"),
        "AmberwayRoute": ("Route1", "LAYOUT_ROUTE1", "LAYOUT_AMBERWAY_ROUTE"),
        "LumenTown_ResearchLab": ("PalletTown_ProfessorOaksLab", "LAYOUT_PALLET_TOWN_PROFESSOR_OAKS_LAB", "LAYOUT_LUMEN_TOWN_RESEARCH_LAB"),
    }
    copy_pairs = []
    for new_name, (old_dir, old_layout, _) in layout_sources.items():
        for filename in ("border.bin", "map.bin"):
            src = root / "data/layouts" / old_dir / filename
            dst = root / "data/layouts" / new_name / filename
            if not src.is_file():
                raise ValueError(f"Missing template layout asset: {src}")
            if dst.exists():
                raise ValueError(f"Refusing to overwrite existing layout asset: {dst}")
            copy_pairs.append((src, dst))

    changes: dict[Path, str] = {}
    def read(rel: str) -> str:
        return (root / rel).read_text(encoding="utf-8")

    c = read("src/new_game.c")
    c = replace_once(
        c,
        "    SetWarpDestination(MAP_GROUP(MAP_PALLET_TOWN_PLAYERS_HOUSE_2F), MAP_NUM(MAP_PALLET_TOWN_PLAYERS_HOUSE_2F), -1, 6, 6);",
        "    VarSet(VAR_MAP_SCENE_PALLET_TOWN_PROFESSOR_OAKS_LAB, 1);\n    SetWarpDestination(MAP_GROUP(MAP_LUMEN_TOWN), MAP_NUM(MAP_LUMEN_TOWN), -1, 10, 15);",
        "new game starting warp",
    )
    c = replace_once(c, '#include "constants/maps.h"\n', '#include "constants/maps.h"\n#include "constants/vars.h"\n', "new game variables include")
    changes[root / "src/new_game.c"] = c

    changes[root / "src/data/pokemon/species_info.h"] = transform_species_info(read("src/data/pokemon/species_info.h"))
    changes[root / "src/data/text/species_names.h"] = transform_species_names(read("src/data/text/species_names.h"))
    changes[root / "src/data/pokemon/evolution.h"] = replace_once(
        read("src/data/pokemon/evolution.h"),
        "[SPECIES_IVYSAUR]    = {{EVO_LEVEL, 32, SPECIES_VENUSAUR}},",
        "[SPECIES_IVYSAUR]    = {{EVO_LEVEL, 36, SPECIES_VENUSAUR}},",
        "Thornyr evolution level",
    )
    changes[root / "src/data/pokemon/pokedex_entries.h"] = transform_pokedex_entries(read("src/data/pokemon/pokedex_entries.h"))
    for lang in ("fr", "lg"):
        rel = f"src/data/pokemon/pokedex_text_{lang}.h"
        changes[root / rel] = transform_pokedex_text(read(rel))
    for label, rel in [
        ("front", "src/data/pokemon_graphics/front_pic_coordinates.h"),
        ("back", "src/data/pokemon_graphics/back_pic_coordinates.h"),
    ]:
        coord = read(rel)
        for key in SPECIES:
            coord = transform_coordinates(coord, key, label)
        changes[root / rel] = coord

    groups = json.loads(read("data/maps/map_groups.json"))
    groups["gMapGroup_TownsAndRoutes"].extend(["LumenTown", "AmberwayRoute"])
    groups["gMapGroup_IndoorPallet"].append("LumenTown_ResearchLab")
    changes[root / "data/maps/map_groups.json"] = pretty_json(groups)

    layouts = json.loads(read("data/layouts/layouts.json"))
    if any(entry.get("id") in {"LAYOUT_LUMEN_TOWN", "LAYOUT_AMBERWAY_ROUTE", "LAYOUT_LUMEN_TOWN_RESEARCH_LAB"} for entry in layouts["layouts"]):
        raise ValueError("One or more Lumen Town layout IDs already exist.")
    template_map = {entry["id"]: entry for entry in layouts["layouts"] if isinstance(entry, dict) and "id" in entry}
    missing_layouts = [layout_id for _, (_, layout_id, _) in layout_sources.items() if layout_id not in template_map]
    if missing_layouts:
        raise ValueError("Template layouts not found in data/layouts/layouts.json: " + ", ".join(missing_layouts))
    for new_name, (old_dir, old_id, new_id) in layout_sources.items():
        entry = dict(template_map[old_id])
        entry["id"] = new_id
        entry["name"] = new_name + "_Layout"
        entry["border_filepath"] = f"data/layouts/{new_name}/border.bin"
        entry["blockdata_filepath"] = f"data/layouts/{new_name}/map.bin"
        layouts["layouts"].append(entry)
    changes[root / "data/layouts/layouts.json"] = pretty_json(layouts)

    town = json.loads(read("data/maps/PalletTown/map.json"))
    town.update({"id": "MAP_LUMEN_TOWN", "name": "LumenTown", "layout": "LAYOUT_LUMEN_TOWN"})
    town["connections"] = [{"map": "MAP_AMBERWAY_ROUTE", "offset": 0, "direction": "up"}]
    town["object_events"] = []
    town["warp_events"] = [{"x": 16, "y": 13, "elevation": 0, "dest_map": "MAP_LUMEN_TOWN_RESEARCH_LAB", "dest_warp_id": "0"}]
    town["coord_events"] = []
    town["bg_events"] = []
    changes[root / "data/maps/LumenTown/map.json"] = pretty_json(town)

    route = json.loads(read("data/maps/Route1/map.json"))
    route.update({"id": "MAP_AMBERWAY_ROUTE", "name": "AmberwayRoute", "layout": "LAYOUT_AMBERWAY_ROUTE"})
    route["connections"] = [{"map": "MAP_LUMEN_TOWN", "offset": 0, "direction": "down"}]
    route["object_events"] = []
    route["warp_events"] = []
    route["coord_events"] = []
    route["bg_events"] = []
    changes[root / "data/maps/AmberwayRoute/map.json"] = pretty_json(route)

    lab = rename_script_references(json.loads(read(f"data/maps/{LAB_PREFIX_OLD}/map.json")))
    lab.update({"id": "MAP_LUMEN_TOWN_RESEARCH_LAB", "name": "LumenTown_ResearchLab", "layout": "LAYOUT_LUMEN_TOWN_RESEARCH_LAB"})
    for warp in lab["warp_events"]:
        warp["dest_map"] = "MAP_LUMEN_TOWN"
        warp["dest_warp_id"] = "0"
    for event in lab.get("object_events", []):
        if event.get("local_id") == "LOCALID_OAKS_LAB_PROF_OAK":
            event["graphics_id"] = "OBJ_EVENT_GFX_SCIENTIST"
        elif event.get("local_id") == "LOCALID_OAKS_LAB_RIVAL":
            event["graphics_id"] = "OBJ_EVENT_GFX_BOY"
    changes[root / "data/maps/LumenTown_ResearchLab/map.json"] = pretty_json(lab)

    scripts = read(f"data/maps/{LAB_PREFIX_OLD}/scripts.inc").replace(LAB_PREFIX_OLD, LAB_PREFIX_NEW)
    scripts = scripts.replace("Text_RivalVictory", f"{LAB_PREFIX_NEW}_Text_RivalVictory")
    texts = read(f"data/maps/{LAB_PREFIX_OLD}/text.inc").replace(LAB_PREFIX_OLD, LAB_PREFIX_NEW)
    texts = texts.replace("Text_RivalVictory", f"{LAB_PREFIX_NEW}_Text_RivalVictory")
    texts = replace_text_literals(texts)
    changes[root / "data/maps/LumenTown_ResearchLab/scripts.inc"] = scripts
    changes[root / "data/maps/LumenTown_ResearchLab/text.inc"] = texts

    includes = read("data/event_scripts.s")
    includes = replace_once(
        includes,
        f'\t.include "data/maps/{LAB_PREFIX_OLD}/scripts.inc"\n',
        f'\t.include "data/maps/{LAB_PREFIX_OLD}/scripts.inc"\n\t.include "data/maps/{LAB_PREFIX_NEW}/scripts.inc"\n',
        "new research lab script include",
    )
    includes = replace_once(
        includes,
        f'\t.include "data/maps/{LAB_PREFIX_OLD}/text.inc"\n',
        f'\t.include "data/maps/{LAB_PREFIX_OLD}/text.inc"\n\t.include "data/maps/{LAB_PREFIX_NEW}/text.inc"\n',
        "new research lab text include",
    )
    changes[root / "data/event_scripts.s"] = includes

    # Run the authored asset generator only after all source anchors validate.
    return changes, copy_pairs


def apply(root: Path) -> None:
    root = root.resolve()
    if not (root / "Makefile").is_file() or not (root / ".git").exists():
        raise ValueError("Pass the root of a clean pret/pokefirered Git checkout.")
    if not (root / "include/constants/pokemon.h").read_text(encoding="utf-8").count("#define TYPE_LIGHT"):
        raise ValueError("Apply apply_supremon_types.py first so Light/Sound/Cosmic are defined.")
    changes, copy_pairs = build_changes(root)
    # Validate the sibling asset generator exists before touching the checkout.
    generator = Path(__file__).resolve().with_name("generate_supremon_starter_art.py")
    if not generator.is_file():
        raise ValueError(f"Missing asset generator: {generator}")
    for path, content in changes.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
        print(f"patched {path.relative_to(root)}")
    for src, dst in copy_pairs:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        print(f"copied {src.relative_to(root)} -> {dst.relative_to(root)}")
    subprocess.run([sys.executable, str(generator), str(root)], check=True)
    print("Supremon starter + map scaffold applied. Build and emulator-test before calling it playable.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("decomp_checkout", type=Path)
    args = parser.parse_args()
    try:
        apply(args.decomp_checkout)
    except (OSError, ValueError, KeyError, json.JSONDecodeError, subprocess.CalledProcessError) as exc:
        print(f"Supremon starter patch aborted: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Add Supremon's first gym to a FireRed decompilation after the type/starter patches."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path


OLD_PREFIX = "PewterCity_Gym"
NEW_PREFIX = "LumenTown_VerdantGarden"


def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise ValueError(f"{label}: expected one exact anchor; found {count}")
    return text.replace(old, new, 1)


def replace_field(body: str, pattern: str, replacement: str, label: str) -> str:
    updated, count = re.subn(pattern, replacement, body, count=1, flags=re.MULTILINE)
    if count != 1:
        raise ValueError(f"{label}: expected one field; found {count}")
    return updated


def transform_brock_party(text: str) -> str:
    pattern = re.compile(
        r"(?ms)^static const struct TrainerMonNoItemCustomMoves sParty_LeaderBrock\[\] = \{\n.*?^\};"
    )
    replacement = """static const struct TrainerMonNoItemCustomMoves sParty_LeaderBrock[] = {
    {
        .iv = 0,
        .lvl = 10,
        .species = SPECIES_BULBASAUR,
        .moves = {MOVE_TACKLE, MOVE_GROWL, MOVE_LEECH_SEED, MOVE_VINE_WHIP},
    },
    {
        .iv = 0,
        .lvl = 12,
        .species = SPECIES_CATERPIE,
        .moves = {MOVE_TACKLE, MOVE_STRING_SHOT, MOVE_NONE, MOVE_NONE},
    },
};"""
    updated, count = pattern.subn(lambda _: replacement, text, count=1)
    if count != 1:
        raise ValueError(f"sParty_LeaderBrock: expected one party; found {count}")
    return updated


def transform_hazel_trainer(text: str) -> str:
    pattern = re.compile(
        r"(?ms)(^[ \t]*\[TRAINER_LEADER_BROCK\] = \{\n)(.*?)(^[ \t]*\},)"
    )
    matches = list(pattern.finditer(text))
    if len(matches) != 1:
        raise ValueError(f"TRAINER_LEADER_BROCK: expected one trainer record; found {len(matches)}")
    match = matches[0]
    body = match.group(2)
    body = replace_field(
        body,
        r"^([ \t]*\.encounterMusic_gender[ \t]*=[ \t]*)TRAINER_ENCOUNTER_MUSIC_MALE([ \t]*,)",
        r"\g<1>TRAINER_ENCOUNTER_MUSIC_FEMALE\g<2>",
        "Hazel encounter music",
    )
    body = replace_field(
        body,
        r"^([ \t]*\.trainerPic[ \t]*=[ \t]*)TRAINER_PIC_LEADER_BROCK([ \t]*,)",
        r"\g<1>TRAINER_PIC_LEADER_ERIKA\g<2>",
        "Hazel trainer portrait",
    )
    body = replace_field(
        body,
        r'^([ \t]*\.trainerName[ \t]*=[ \t]*)_\("BROCK"\)(,)',
        r'\g<1>_("HAZEL")\g<2>',
        "Hazel trainer name",
    )
    return text[:match.start(2)] + body + text[match.end(2):]


def rebrand_strings(text: str) -> str:
    substitutions = (
        ("BOULDERBADGE", "VERDANTBADGE"),
        ("BROCK", "HAZEL"),
        ("Brock", "Hazel"),
        ("PEWTER", "LUMEN"),
        ("Pewter", "Lumen"),
        ("rock-hard", "garden-strong"),
        ("rock hard", "grove-strong"),
        ("ROCK type", "GRASS type"),
        ("Rock type", "Grass type"),
        ("ROCK TOMB", "BULLET SEED"),
        ("TM39", "TM09"),
    )

    def sub(match: re.Match[str]) -> str:
        value = match.group(2)
        for old, new in substitutions:
            value = value.replace(old, new)
        return match.group(1) + value + match.group(3)

    return re.sub(r'(^[ \t]*\.string[ \t]+")([^"]*)(")', sub, text, flags=re.MULTILINE)


def rebrand_map_references(value):
    if isinstance(value, str):
        value = value.replace(OLD_PREFIX, NEW_PREFIX)
        value = value.replace("EventScript_Brock", "EventScript_Hazel")
        value = value.replace("Text_Brock", "Text_Hazel")
        value = value.replace("DefeatedBrock", "DefeatedHazel")
        value = value.replace("GiveTM39", "GiveTM09")
        value = value.replace("NoRoomForTM39", "NoRoomForTM09")
        value = value.replace("ReceivedTM39FromBrock", "ReceivedTM09FromHazel")
        value = value.replace("ExplainTM39", "ExplainTM09")
        return value
    if isinstance(value, list):
        return [rebrand_map_references(item) for item in value]
    if isinstance(value, dict):
        return {key: rebrand_map_references(item) for key, item in value.items()}
    return value


def pretty_json(data: dict) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def build_changes(root: Path) -> tuple[dict[Path, str], list[tuple[Path, Path]]]:
    source_paths = [
        "src/data/trainer_parties.h", "src/data/trainers.h",
        "data/maps/LumenTown/map.json", "data/maps/LumenTown_ResearchLab/map.json",
        "data/maps/PewterCity_Gym/map.json", "data/maps/PewterCity_Gym/scripts.inc",
        "data/maps/PewterCity_Gym/text.inc", "data/event_scripts.s",
        "data/maps/map_groups.json", "data/layouts/layouts.json",
    ]
    missing = [name for name in source_paths if not (root / name).is_file()]
    if missing:
        raise ValueError("Run the type and starter patchers first; missing: " + ", ".join(missing))
    if (root / f"data/maps/{NEW_PREFIX}/map.json").exists():
        raise ValueError("Verdant Garden already exists; refusing to overwrite a prior or partial patch.")

    copy_pairs = []
    for filename in ("border.bin", "map.bin"):
        src = root / "data/layouts/PewterCity_Gym" / filename
        dst = root / "data/layouts/VerdantGarden" / filename
        if not src.is_file():
            raise ValueError(f"Missing Pewter Gym layout template asset: {src}")
        if dst.exists():
            raise ValueError(f"Refusing to overwrite existing layout asset: {dst}")
        copy_pairs.append((src, dst))

    changes: dict[Path, str] = {}

    parties_path = root / "src/data/trainer_parties.h"
    changes[parties_path] = transform_brock_party(parties_path.read_text(encoding="utf-8"))
    trainers_path = root / "src/data/trainers.h"
    changes[trainers_path] = transform_hazel_trainer(trainers_path.read_text(encoding="utf-8"))

    groups = json.loads((root / "data/maps/map_groups.json").read_text(encoding="utf-8"))
    group = groups.get("gMapGroup_IndoorPallet")
    if not isinstance(group, list):
        raise ValueError("Expected gMapGroup_IndoorPallet in data/maps/map_groups.json.")
    if "LumenTown_VerdantGarden" in group:
        raise ValueError("Verdant Garden is already registered in gMapGroup_IndoorPallet.")
    group.append("LumenTown_VerdantGarden")
    changes[root / "data/maps/map_groups.json"] = pretty_json(groups)

    layouts_path = root / "data/layouts/layouts.json"
    layouts = json.loads(layouts_path.read_text(encoding="utf-8"))
    entries = layouts.get("layouts", [])
    layout_index = {
        entry["id"]: entry for entry in entries
        if isinstance(entry, dict) and "id" in entry
    }
    if "LAYOUT_PEWTER_CITY_GYM" not in layout_index:
        raise ValueError("LAYOUT_PEWTER_CITY_GYM template was not found.")
    if "LAYOUT_VERDANT_GARDEN" in layout_index:
        raise ValueError("LAYOUT_VERDANT_GARDEN already exists.")
    new_layout = dict(layout_index["LAYOUT_PEWTER_CITY_GYM"])
    new_layout.update({
        "id": "LAYOUT_VERDANT_GARDEN",
        "name": "VerdantGarden_Layout",
        "border_filepath": "data/layouts/VerdantGarden/border.bin",
        "blockdata_filepath": "data/layouts/VerdantGarden/map.bin",
    })
    entries.append(new_layout)
    layouts["layouts"] = entries
    changes[layouts_path] = pretty_json(layouts)

    town_path = root / "data/maps/LumenTown/map.json"
    town = json.loads(town_path.read_text(encoding="utf-8"))
    town["warp_events"] = [
        {"x": 6, "y": 7, "elevation": 0, "dest_map": "MAP_LUMEN_TOWN_VERDANT_GARDEN", "dest_warp_id": "0"},
        {"x": 16, "y": 13, "elevation": 0, "dest_map": "MAP_LUMEN_TOWN_RESEARCH_LAB", "dest_warp_id": "0"},
    ]
    changes[town_path] = pretty_json(town)

    lab_path = root / "data/maps/LumenTown_ResearchLab/map.json"
    lab = json.loads(lab_path.read_text(encoding="utf-8"))
    for warp in lab.get("warp_events", []):
        warp["dest_map"] = "MAP_LUMEN_TOWN"
        warp["dest_warp_id"] = "1"
    changes[lab_path] = pretty_json(lab)

    gym = json.loads((root / "data/maps/PewterCity_Gym/map.json").read_text(encoding="utf-8"))
    gym.update({
        "id": "MAP_LUMEN_TOWN_VERDANT_GARDEN",
        "name": "LumenTown_VerdantGarden",
        "layout": "LAYOUT_VERDANT_GARDEN",
    })
    objects = []
    for obj in gym.get("object_events", []):
        script = obj.get("script", "")
        if "EventScript_Liam" in script:
            continue
        obj = dict(obj)
        if "EventScript_Brock" in script:
            obj["graphics_id"] = "OBJ_EVENT_GFX_ERIKA"
            obj["script"] = "LumenTown_VerdantGarden_EventScript_Hazel"
        else:
            obj["script"] = rebrand_map_references(script)
        objects.append(obj)
    gym["object_events"] = objects
    gym["warp_events"] = [
        {"x": 5, "y": 14, "elevation": 3, "dest_map": "MAP_LUMEN_TOWN", "dest_warp_id": "0"},
        {"x": 6, "y": 14, "elevation": 3, "dest_map": "MAP_LUMEN_TOWN", "dest_warp_id": "0"},
        {"x": 7, "y": 14, "elevation": 3, "dest_map": "MAP_LUMEN_TOWN", "dest_warp_id": "0"},
    ]
    gym["bg_events"] = rebrand_map_references(gym.get("bg_events", []))
    gym["coord_events"] = rebrand_map_references(gym.get("coord_events", []))
    gym["connections"] = None
    changes[root / f"data/maps/{NEW_PREFIX}/map.json"] = pretty_json(gym)

    scripts = (root / "data/maps/PewterCity_Gym/scripts.inc").read_text(encoding="utf-8")
    scripts = scripts.replace(OLD_PREFIX, NEW_PREFIX)
    scripts = scripts.replace("EventScript_Brock", "EventScript_Hazel")
    scripts = scripts.replace("Text_Brock", "Text_Hazel")
    scripts = scripts.replace("DefeatedBrock", "DefeatedHazel")
    scripts = scripts.replace("GiveTM39", "GiveTM09")
    scripts = scripts.replace("NoRoomForTM39", "NoRoomForTM09")
    scripts = scripts.replace("ReceivedTM39FromBrock", "ReceivedTM09FromHazel")
    scripts = scripts.replace("ExplainTM39", "ExplainTM09")
    scripts = scripts.replace("ITEM_TM39", "ITEM_TM09")
    scripts = scripts.replace("FAMECHECKER_BROCK, FCPICKSTATE_COLORED, UpdatePickStateFromSpecialVar8005\n", "")
    scripts = scripts.replace("famechecker FAMECHECKER_BROCK, 1\n", "")
    changes[root / f"data/maps/{NEW_PREFIX}/scripts.inc"] = scripts

    texts = (root / "data/maps/PewterCity_Gym/text.inc").read_text(encoding="utf-8")
    texts = texts.replace(OLD_PREFIX, NEW_PREFIX)
    texts = texts.replace("Text_Brock", "Text_Hazel")
    texts = texts.replace("ReceivedTM39FromBrock", "ReceivedTM09FromHazel")
    texts = texts.replace("ExplainTM39", "ExplainTM09")
    texts = texts.replace("NoRoomForTM39", "NoRoomForTM09")
    texts = texts.replace("Text_TakeThisWithYou", "Text_TakeThisWithYou")
    texts = rebrand_strings(texts)
    changes[root / f"data/maps/{NEW_PREFIX}/text.inc"] = texts

    scripts_inc_path = root / "data/event_scripts.s"
    scripts_inc = scripts_inc_path.read_text(encoding="utf-8")
    scripts_inc = replace_once(
        scripts_inc,
        '\t.include "data/maps/PewterCity_Gym/scripts.inc"\n',
        '\t.include "data/maps/PewterCity_Gym/scripts.inc"\n\t.include "data/maps/LumenTown_VerdantGarden/scripts.inc"\n',
        "Verdant Garden script include",
    )
    scripts_inc = replace_once(
        scripts_inc,
        '\t.include "data/maps/PewterCity_Gym/text.inc"\n',
        '\t.include "data/maps/PewterCity_VerdantGarden/text.inc"\n' if False else '\t.include "data/maps/PewterCity_Gym/text.inc"\n\t.include "data/maps/LumenTown_VerdantGarden/text.inc"\n',
        "Verdant Garden text include",
    )
    changes[scripts_inc_path] = scripts_inc

    return changes, copy_pairs


def apply(root: Path) -> None:
    root = root.resolve()
    if not (root / "Makefile").is_file() or not (root / ".git").exists():
        raise ValueError("Pass the root of a clean pret/pokefirered Git checkout.")
    if not (root / "data/maps/LumenTown/map.json").is_file():
        raise ValueError("Run apply_supremon_starters.py first.")
    changes, copy_pairs = build_changes(root)
    for path, content in changes.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
        print(f"patched {path.relative_to(root)}")
    for src, dst in copy_pairs:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        print(f"copied {src.relative_to(root)} -> {dst.relative_to(root)}")
    print("Verdant Garden gym script/data scaffold applied. Compile and emulator-test before calling it playable.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("decomp_checkout", type=Path)
    args = parser.parse_args()
    try:
        apply(args.decomp_checkout)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"Supremon gym patch aborted: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

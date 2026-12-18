#!/usr/bin/env python3
"""Add the first working Supremon ferry loop to a patched pret/pokefirered checkout."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise ValueError(f"{label}: expected one exact anchor; found {count}")
    return text.replace(old, new, 1)


def pretty_json(data: dict) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def town_with_captain(town: dict) -> dict:
    town = json.loads(json.dumps(town))
    events = town.setdefault("object_events", [])
    if any(event.get("script") == "LumenTown_EventScript_FerryCaptain" for event in events):
        raise ValueError("The Lumen Town ferry captain is already registered.")
    events.append({
        "type": "object",
        "graphics_id": "OBJ_EVENT_GFX_SAILOR",
        "x": 17,
        "y": 16,
        "elevation": 3,
        "movement_type": "MOVEMENT_TYPE_FACE_UP",
        "movement_range_x": 1,
        "movement_range_y": 1,
        "trainer_type": "TRAINER_TYPE_NONE",
        "trainer_sight_or_berry_tree_id": "0",
        "script": "LumenTown_EventScript_FerryCaptain",
        "flag": "0"
    })
    return town


def port_map_from_template(template: dict, *, map_id: str, name: str, section: str, script_prefix: str) -> dict:
    result = json.loads(json.dumps(template))
    result["id"] = map_id
    result["name"] = name
    result["region_map_section"] = section
    result["show_map_name"] = True
    result["connections"] = None
    # Explicit NPC scripts control boarding. Never leave the template's One Island warp behind.
    result["warp_events"] = []
    objects = result.get("object_events", [])
    if len(objects) < 2:
        raise ValueError("Island Harbor template must contain the Seagallop and Sailor objects.")
    objects[0]["script"] = "0x0"
    objects[1]["script"] = f"{script_prefix}_EventScript_Sailor"
    result["object_events"] = objects[:2]
    return result


def map_groups_with_ferries(groups: dict) -> dict:
    groups = json.loads(json.dumps(groups))
    kanto = groups.get("gMapGroup_IndoorPallet")
    islands = groups.get("gMapGroup_IndoorThreeIslandRoute")
    if not isinstance(kanto, list) or not isinstance(islands, list):
        raise ValueError("Expected the upstream Kanto and island indoor map groups.")
    if "LumenHarbor" in kanto or "Amberport" in islands:
        raise ValueError("A Supremon ferry map is already registered.")
    kanto.append("LumenHarbor")
    islands.append("Amberport")
    return groups


def build_changes(root: Path) -> dict[Path, str]:
    required = [
        "data/maps/LumenTown/map.json",
        "data/maps/LumenTown_ResearchLab/map.json",
        "data/maps/LumenTown_VerdantGarden/map.json",
        "data/maps/OneIsland_Harbor/map.json",
        "data/maps/map_groups.json",
        "data/event_scripts.s",
        "include/constants/pokemon.h",
    ]
    missing = [path for path in required if not (root / path).is_file()]
    if missing:
        raise ValueError("Run type, starter, and gym patchers first; missing: " + ", ".join(missing))
    for path in (
        "data/maps/LumenHarbor/map.json",
        "data/maps/LumenHarbor/scripts.inc",
        "data/maps/LumenHarbor/text.inc",
        "data/maps/Amberport/map.json",
        "data/maps/Amberport/scripts.inc",
        "data/maps/Amberport/text.inc",
        "data/maps/LumenTown/scripts.inc",
        "data/maps/LumenTown/text.inc",
    ):
        if (root / path).exists():
            raise ValueError(f"Ferry scaffold already exists; refusing to overwrite {path}")

    def read(relative: str) -> str:
        return (root / relative).read_text(encoding="utf-8")

    changes: dict[Path, str] = {}

    town = json.loads(read("data/maps/LumenTown/map.json"))
    town = town_with_captain(town)
    changes[root / "data/maps/LumenTown/map.json"] = pretty_json(town)

    template = json.loads(read("data/maps/OneIsland_Harbor/map.json"))
    lumen_port = port_map_from_template(
        template,
        map_id="MAP_LUMEN_HARBOR",
        name="LumenHarbor",
        section="MAPSEC_PALLET_TOWN",
        script_prefix="LumenHarbor",
    )
    amber_port = port_map_from_template(
        template,
        map_id="MAP_AMBERPORT",
        name="Amberport",
        section="MAPSEC_ONE_ISLAND",
        script_prefix="Amberport",
    )
    changes[root / "data/maps/LumenHarbor/map.json"] = pretty_json(lumen_port)
    changes[root / "data/maps/Amberport/map.json"] = pretty_json(amber_port)

    groups = json.loads(read("data/maps/map_groups.json"))
    groups = map_groups_with_ferries(groups)
    changes[root / "data/maps/map_groups.json"] = pretty_json(groups)

    changes[root / "data/maps/LumenTown/scripts.inc"] = """LumenTown_MapScripts::
	.byte 0

LumenTown_EventScript_FerryCaptain::
	lock
	faceplayer
	goto_if_unset FLAG_BADGE01_GET, LumenTown_EventScript_FerryLocked
	msgbox LumenTown_Text_FerryReady, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, LumenTown_EventScript_FerryDeclined
	warp MAP_LUMEN_HARBOR, 8, 4
	waitstate
	release
	end

LumenTown_EventScript_FerryLocked::
	msgbox LumenTown_Text_FerryLocked
	release
	end

LumenTown_EventScript_FerryDeclined::
	msgbox LumenTown_Text_FerryDeclined
	release
	end
"""

    changes[root / "data/maps/LumenTown/text.inc"] = """LumenTown_Text_FerryReady::
	.string "The SHELLWIND ferry is ready to sail.\\p"
	.string "Head to LUMEN HARBOR?\\p"
	.string "The captain will take you to the island route.$"

LumenTown_Text_FerryLocked::
	.string "The ferry is not taking passengers yet.\\p"
	.string "Earn the VERDANT BADGE first.$"

LumenTown_Text_FerryDeclined::
	.string "No rush. The sea can wait.$"
"""

    changes[root / "data/maps/LumenHarbor/scripts.inc"] = """LumenHarbor_MapScripts::
	.byte 0

LumenHarbor_EventScript_Sailor::
	lock
	faceplayer
	msgbox LumenHarbor_Text_SailToAmberport, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, LumenHarbor_EventScript_Stay
	warp MAP_AMBERPORT, 8, 4
	waitstate
	release
	end

LumenHarbor_EventScript_Stay::
	msgbox LumenHarbor_Text_StayAtHarbor
	release
	end
"""

    changes[root / "data/maps/LumenHarbor/text.inc"] = """LumenHarbor_Text_SailToAmberport::
	.string "The SHELLWIND is bound for AMBERPORT.\\p"
	.string "Board the ferry now?\\p"
	.string "The voyage crosses into the VEYRA ISLES.$"

LumenHarbor_Text_StayAtHarbor::
	.string "You decide to wait for another departure.$"
"""

    changes[root / "data/maps/Amberport/scripts.inc"] = """Amberport_MapScripts::
	.byte 0

Amberport_EventScript_Sailor::
	lock
	faceplayer
	msgbox Amberport_Text_ReturnToLumen, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Amberport_EventScript_Stay
	warp MAP_LUMEN_TOWN, 10, 15
	waitstate
	release
	end

Amberport_EventScript_Stay::
	msgbox Amberport_Text_StayAtPort
	release
	end
"""

    changes[root / "data/maps/Amberport/text.inc"] = """Amberport_Text_ReturnToLumen::
	.string "The SHELLWIND is returning to LUMEN TOWN.\\p"
	.string "Sail back to the AURELIA MAINLAND?\\p"
	.string "The crossing is calm today.$"

Amberport_Text_StayAtPort::
	.string "You stay in AMBERPORT for now.$"
"""

    includes = read("data/event_scripts.s")
    lab_text_include = '\t.include "data/maps/LumenTown_ResearchLab/text.inc"\n'
    if lab_text_include not in includes:
        raise ValueError("Could not find the Lumen Town Research Lab text include. Run the starter patcher first.")
    additions = "\n".join([
        '\t.include "data/maps/LumenTown/scripts.inc"',
        '\t.include "data/maps/LumenTown/text.inc"',
        '\t.include "data/maps/LumenHarbor/scripts.inc"',
        '\t.include "data/maps/LumenHarbor/text.inc"',
        '\t.include "data/maps/Amberport/scripts.inc"',
        '\t.include "data/maps/Amberport/text.inc"',
    ]) + "\n"
    includes = replace_once(includes, lab_text_include, lab_text_include + additions, "ferry event-script includes")
    changes[root / "data/event_scripts.s"] = includes

    return changes


def apply(root: Path) -> None:
    root = root.resolve()
    if not (root / "Makefile").is_file() or not (root / ".git").exists():
        raise ValueError("Pass the root of a clean pret/pokefirered Git checkout.")
    changes = build_changes(root)
    for path, content in changes.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\\n")
        print(f"patched {path.relative_to(root)}")
    print("Supremon Shellwind ferry loop applied. Compile and emulator-test before calling it playable.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("decomp_checkout", type=Path)
    args = parser.parse_args()
    try:
        apply(args.decomp_checkout)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"Supremon ferry patch aborted: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

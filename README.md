# SUPREMON: Shards of Destiny

**This branch is the migration to a real Pokémon FireRed ROM hack.** The existing `main` branch contains the earlier standalone GBA homebrew prototype. This branch does not use that homebrew engine as the game engine.

The ROM-hack target is the upstream [pret/pokefirered decompilation](https://github.com/pret/pokefirered). This repository contains original Supremon design/data and a patch layer for that engine. It does not contain a commercial FireRed ROM.

## Current implementation status

The first engine slice is in [`romhack/`](romhack/README.md):

- A complete 20-by-20 matchup matrix: FireRed's original 17 playable types plus Light, Sound, and Cosmic.
- A checked patch tool for new type IDs, battle effectiveness overrides, visible type labels, battle-message phrases, and the Union Room type picker.
- Automated chart regression tests and a dedicated GitHub Actions check.

**This is not playable yet.** The source patch still needs to be applied to a clean decompilation checkout, compiled locally, and tested in an emulator. New type icons/palettes, moves, the 329-species roster, original regions/maps, ferry events, 20 gyms, and story progression remain future implementation milestones.

## Apply the current patch slice

From the root of this repository, clone a separate engine checkout and apply the patch:

```sh
git clone https://github.com/pret/pokefirered.git pokefirered-supremon
python3 romhack/tools/apply_supremon_types.py ./pokefirered-supremon
```

Follow the upstream [build instructions](https://github.com/pret/pokefirered/blob/master/INSTALL.md). Building requires a clean FireRed USA v1.0 ROM that you legally obtained; this repository will not distribute that ROM.

## Tests

```sh
python3 -m unittest discover -s romhack/tests -v
```

The long-term target remains **329 unique creatures, exactly 20 playable types, 20 gyms, three original regions connected by working ferries, and FireRed-style GBA battle/exploration/save behavior**. Implementation will proceed in buildable slices, with actual build and emulator verification before a milestone is called finished.

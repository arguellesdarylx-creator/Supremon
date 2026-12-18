# Supremon FireRed ROM-hack foundation

This directory is the first **real ROM-hack implementation layer** for **SUPREMON: Shards of Destiny**. The engine target is the upstream [pret/pokefirered](https://github.com/pret/pokefirered) decompilation, not the previous standalone GBA homebrew engine in the root of this repository.

## Implemented in this first slice

- A complete, machine-readable 20-by-20 type chart: FireRed's original 17 playable types plus Light, Sound, and Cosmic.
- A cautious patch tool that modifies known FireRed source files for new type IDs, battle effectiveness, visible type names, battle-message phrases, and the Union Room type picker.
- Automated regression tests for the complete type matrix and patcher source transformations.
- A structured 3-region world progression spec with 20 distinct gym leaders/types, level curve, ferry links, original starter evolution concepts, story beats, and an honest 329-species production checklist.
- An original pixel-art/data pipeline for 17 species: nine starter-line species and eight early-route species, with a first catchable wildlife table for Amberway Route.

## Not implemented yet

This is the **foundation, not a finished game**. The world progression file is content data only: it is not yet connected to in-game map scripts, trainer parties, badges, or ferry warps. The type patch still needs custom battle/menu type icons and palette/UI QA. TM disc palette slots are wired, but this has not yet been emulator-tested. The 329-species roster is not complete. Seventeen species have an original first-pass sprite/palette/icon/footprint and species-data pass, and Amberway Route has three catchable species configured. The other 312 species still require original art, animations/cries, complete move/evolution data, Pokédex entries and encounters. The 20 gyms, regions, ferries, rival, faction, story and save/load loop also need to be wired into FireRed and playtested.

## Apply the current patch slice to a separate engine checkout

From the root of this repository:

```sh
git clone https://github.com/pret/pokefirered.git pokefirered-supremon
python3 romhack/tools/apply_supremon_types.py ./pokefirered-supremon
```

Follow upstream [build instructions](https://github.com/pret/pokefirered/blob/master/INSTALL.md). Building the final ROM requires a clean FireRed USA v1.0 ROM legally obtained by you. This repository does not include a commercial ROM.

## Tests

```sh
python3 -m unittest discover -s romhack/tests -v
```

The upstream decompilation's README documents FireRed USA v1.0 SHA-1 as `41cb23d8dccc8ebd7c649cd8fbb58eeace6e2fdc`. Public releases should distribute only a patch for a matching user-owned ROM, not the ROM itself.

## Design target

The game will have **329 unique original creatures**, exactly **20 playable types**, **20 gyms**, three original regions connected by working ferry services, an Elite Four and Champion, and FireRed-style GBA battles, exploration, catching, evolutions, and saving.

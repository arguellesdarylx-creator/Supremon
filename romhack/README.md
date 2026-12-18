# Supremon FireRed ROM-hack foundation

This directory is the first **real ROM-hack implementation layer** for **SUPREMON: Shards of Destiny**. The engine target is the upstream [pret/pokefirered](https://github.com/pret/pokefirered) decompilation, not the previous standalone GBA homebrew engine in the root of this repository.

## Implemented in this first slice

- A complete, machine-readable 20-by-20 type chart: FireRed's original 17 playable types plus Light, Sound, and Cosmic.
- A cautious patch tool that modifies the known FireRed source files for type IDs, the battle effectiveness table, battle type-name strings, the battle-message phrase table, and the Union Room type picker.
- Automated regression checks for the full matrix, preserved FireRed IDs, and the new interactions.

## Not implemented yet

This is the **first engine slice**, not a completed game. It does not yet add 329 species, new creature art, new type icons/palettes, custom moves, new towns/routes, the 20 gyms, ferry scripts, or the full story. Those will be layered in after the type-system patch is reviewed and can be built against a local decompilation checkout.

## Apply the patch to a separate clean checkout

Use a separate working copy of pret's repository so this project never edits the upstream checkout or the old homebrew build by accident:

```sh
git clone https://github.com/pret/pokefirered.git pokefirered-supremon
python3 romhack/tools/apply_supremon_types.py ./pokefirered-supremon
```

The patcher validates every expected source anchor before writing any file and refuses a partly modified/unrecognised checkout. It never downloads or includes a commercial ROM. Build the patched checkout using pret's [INSTALL.md](https://github.com/pret/pokefirered/blob/master/INSTALL.md) and a clean FireRed USA v1.0 ROM legally obtained by you.

## Checks

```sh
python3 -m unittest discover -s romhack/tests -v
```

The source patch still needs a real local build and emulator pass before it should be called playable. The new types currently have text names and combat effectiveness wiring; new visual icons, palettes, and real moves are a separate next step.

## Base-game and distribution

The upstream decompilation's README documents its known FireRed USA v1.0 SHA-1 as `41cb23d8dccc8ebd7c649cd8fbb58eeace6e2fdc`. This repository does not include a commercial ROM. Future public releases should distribute only a patch for a matching user-owned ROM.

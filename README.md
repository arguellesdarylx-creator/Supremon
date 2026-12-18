# SUPREMON: Shards of Destiny

An original monster-catching RPG project for Game Boy Advance, beginning in **Aurelia**, in **Lumen Town**. This repository starts with a tiny playable town prototype and a build pipeline. It is not yet the full RPG.

## Current prototype
- GBA Mode 3 pixel-art scene
- Move the player around Lumen Town with the D-pad
- House, trees, pond, signpost, meadow and flowers
- Builds a `supremon.gba` ROM with devkitARM/devkitPro

## Controls
- D-pad: move

## Build locally
Install devkitPro with the GBA development tools, then run:

```sh
make
```

The output should be `supremon.gba`. Test it in a GBA emulator before using it on hardware.

## Automatic build
GitHub Actions runs the workflow in `.github/workflows/build.yml` and uploads the ROM as an artifact when the toolchain build succeeds.

## Roadmap
1. Tile-based map and collision
2. Dialogue and interaction button
3. Original Supremon creatures and starter choice
4. Turn-based battles, capture and party menu
5. Route 1: Meadowpath, NPCs, quests and save system

All creature names, designs, story and assets should be original. The project currently contains only the opening scene, not the promised 329-creature full game.

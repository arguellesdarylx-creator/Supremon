# SUPREMON: Shards of Destiny

An original monster-catching RPG for Game Boy Advance, beginning in **Aurelia**, in **Lumen Town**. The first milestone is intentionally limited to the starting town before expanding into routes and the larger RPG.

## Current prototype
- Original GBA-style pixel-art scene rendered in Mode 3
- Four town buildings: player home, research lab, healing house, and supply shop
- Main avenue, connecting paths, plaza, garden details, trees, pond, flowers, signboards, and two townsfolk
- Original trainer sprite with a simple walking animation
- D-pad movement with basic boundaries and obstacle checks
- GitHub Actions build that produces a `supremon.gba` ROM artifact

The uploaded Pokémon FireRed ROM is a visual reference only. Pokémon's exact sprites and tiles are not copied into SUPREMON; the project uses original artwork and its own town layout.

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

## Next milestones
1. Improve the Lumen Town tile art and add dialogue/interactions
2. Add building entrances and interior maps
3. Add the original starter Supremon choice
4. Add turn-based battles, capture, party, and inventory
5. Build Route 1: Meadowpath, then expand the world

All creature names, designs, story, sprites, and maps should be original. The project is still an early prototype, not the complete 329-creature RPG.

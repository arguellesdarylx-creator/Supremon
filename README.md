# SUPREMON: Shards of Destiny

An original Game Boy Advance monster-catching RPG set in Aurelia. This is now a connected overworld prototype rather than a single static Lumen Town screen.

## What is implemented

- **25 connected areas** in a five-by-five regional layout. Every area has explicit north/east/south/west connections and walking transitions.
- **Distinct locations and biomes:** Lumen Town, Route 1 Meadowpath, Amberway, Petalwood Grove, Whisper Grove, Moonshard Forest, Pebblebrook, Sunfield Crossing, Tideglass Coast, Saltglass Beach, Windmill Rise, Emberpass, Highvale City, Skyglass Ruins, Frostfang Peak, Crystal Lake, Sunspire Shrine, Moonlit Marsh, Mossbell Hollow, Fernroot Vale, Duskfen Trail, Ashen Crater, Cinder Wastes, Magma Caves, and Starfall Observatory.
- **Landmarks per area:** houses, a windmill, shrines, ruins, crystals, pools, bridges, a crater, mushrooms, snowy peaks, an observatory, shore details, and route signboards.
- **329-entry original Supremon Codex.** The first 64 are named anchor species with authored morphology descriptors. The additional 265 are generated from reproducible name roots and distinct combinations of body plans, head features, appendages, tails, patterns, size, and elemental palette. They are not Pokémon sprites or Pokémon species.
- **Overworld encounters** in tall grass, with habitat-specific creature pools and generated forms in the wider region.
- **Starter choice** near the Lumen Town laboratory, a capture-orb loop, owned-species tracking, and a Codex screen.
- **Original pixel art** rendered in Mode 3 with an EWRAM backbuffer and VBlank DMA transfer to avoid drawing directly into visible VRAM.

The uploaded Pokémon FireRed ROM is not included in the build and its map or sprite assets are not copied into SUPREMON. FireRed is a broad genre reference only.

## Controls

- D-pad: move, navigate starter choice and Codex
- A: interact, choose a starter, or throw a capture orb
- B: back out or run from an encounter
- SELECT: regional map
- START: Codex

To choose a starter, walk to the front of the Lumen Town laboratory and press A. Tall grass in outdoor areas can trigger wild encounters. Catching a creature registers it in the Codex.

## Build and test

Install devkitPro with the GBA development tools and run:

```sh
make
```

The output should be `supremon.gba`. GitHub Actions also builds and uploads a ROM artifact on each push. A successful compile does not replace visual testing in a GBA emulator; this revision still needs emulator play-testing for collision edges, transition positions, and the generated creature silhouettes.

## Current scope

This is a substantial world-and-creature systems milestone, **not yet a complete commercial-scale RPG**. The connected region and 329-entry index now exist, but dialogue, polished turn-based battles, party management, story events, trainer battles, shops, evolutions, and the final hand-authored sprite pass are still future work. The 265 generated entries provide distinct, reproducible shape combinations; they are not each individually hand-drawn pixel-by-pixel.

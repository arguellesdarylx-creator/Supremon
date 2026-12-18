/* Original Supremon species roster and visual morphology descriptors.
   All names and creature designs are authored for Shards of Destiny. */
#ifndef SUPREMON_SPECIES_H
#define SUPREMON_SPECIES_H
#include "world.h"

#define SUPREMON_SPECIES_COUNT 329
#define SUPREMON_PARTY_MAX 6

enum {
    ELEM_MOSS = 0, ELEM_EMBER, ELEM_TIDE, ELEM_GALE,
    ELEM_STONE, ELEM_SPARK, ELEM_SHADE, ELEM_CRYSTAL
};

typedef struct {
    const char *name;
    unsigned char element;
    unsigned char body;      /* body plan: 0-15, each maps to a different silhouette */
    unsigned char head;      /* crest, horn, ear, antenna or frill */
    unsigned char extra;     /* wings, shell, fins, petals, spikes or halo */
    unsigned char tail;      /* tail/fin/flame profile */
    unsigned char pattern;   /* markings */
    unsigned char scale;     /* individual size variation */
    unsigned char variant;   /* extra authored/generated silhouette variation */
} SupremonSpecies;

static const SupremonSpecies baseSupremonSpecies[64] = {
    {"Mossprig",   ELEM_MOSS,    7,0,4,2,1,1},
    {"Barkit",     ELEM_MOSS,    1,1,2,4,2,1},
    {"Fernox",     ELEM_MOSS,    4,2,6,4,0,2},
    {"Thornib",    ELEM_MOSS,   13,3,5,6,3,1},
    {"Petalune",   ELEM_MOSS,    0,4,4,4,1,1},
    {"Briarhorn",  ELEM_MOSS,    1,2,6,1,2,2},
    {"Vireleaf",   ELEM_MOSS,   12,5,4,4,3,2},
    {"Canopuff",   ELEM_MOSS,    6,1,2,4,1,2},

    {"Cindlet",    ELEM_EMBER,   0,3,6,3,1,1},
    {"Brimble",    ELEM_EMBER,  13,2,5,3,2,1},
    {"Ashpup",     ELEM_EMBER,   1,1,6,3,0,1},
    {"Pyrolynx",   ELEM_EMBER,   4,2,6,3,3,2},
    {"Scorchit",   ELEM_EMBER,   3,3,1,3,1,1},
    {"Magmutt",    ELEM_EMBER,   6,3,2,3,2,2},
    {"Flarestag",  ELEM_EMBER,  12,2,6,3,3,3},
    {"Vulkaroo",   ELEM_EMBER,   4,4,1,3,0,2},

    {"Drizzle",    ELEM_TIDE,    0,5,3,2,1,1},
    {"Brookfin",   ELEM_TIDE,    8,5,3,2,2,1},
    {"Shellume",   ELEM_TIDE,    6,1,2,2,0,1},
    {"Reeflet",    ELEM_TIDE,    3,4,3,2,2,1},
    {"Wavecrest",  ELEM_TIDE,   12,5,3,2,3,2},
    {"Glimmeray",  ELEM_TIDE,    8,4,1,2,1,2},
    {"Tiderune",   ELEM_TIDE,   14,5,5,2,3,2},
    {"Abyssora",   ELEM_TIDE,   15,3,3,5,0,3},

    {"Zephlet",    ELEM_GALE,    3,0,1,5,1,1},
    {"Plumerin",   ELEM_GALE,   13,4,1,5,2,1},
    {"Skydart",    ELEM_GALE,    8,5,1,5,3,1},
    {"Cloudrake",  ELEM_GALE,   11,2,1,5,0,2},
    {"Gusthorn",   ELEM_GALE,    1,2,1,1,1,2},
    {"Featherox",  ELEM_GALE,    6,2,1,5,2,3},
    {"Nimbuselk",  ELEM_GALE,   12,4,1,5,3,3},
    {"Stormwing",  ELEM_GALE,   11,3,1,5,0,3},

    {"Pebblit",    ELEM_STONE,   9,0,5,0,1,1},
    {"Cragoon",    ELEM_STONE,   1,2,2,0,2,1},
    {"Geodillo",   ELEM_STONE,   6,1,2,0,3,2},
    {"Basalisk",   ELEM_STONE,  12,3,5,0,1,2},
    {"Flintusk",   ELEM_STONE,   4,2,5,0,2,2},
    {"Shardback",  ELEM_STONE,   6,3,2,0,3,3},
    {"Oreling",    ELEM_STONE,   9,4,5,0,0,1},
    {"Mountitan",  ELEM_STONE,   9,3,5,0,1,3},

    {"Zaplet",     ELEM_SPARK,  13,5,7,5,1,1},
    {"Coilume",    ELEM_SPARK,   2,5,7,5,2,2},
    {"Voltkit",    ELEM_SPARK,   1,1,6,5,3,1},
    {"Sparkrake",  ELEM_SPARK,   3,5,1,5,0,2},
    {"Blinkbee",   ELEM_SPARK,   5,5,1,6,1,1},
    {"Thunderhorn",ELEM_SPARK,  12,3,6,5,2,3},
    {"Arcfox",     ELEM_SPARK,   4,1,6,5,3,2},
    {"Stormcoil",  ELEM_SPARK,  15,5,1,5,0,3},

    {"Duskit",     ELEM_SHADE,   0,3,7,1,1,1},
    {"Veilimp",    ELEM_SHADE,   4,3,6,1,2,1},
    {"Gloamoth",   ELEM_SHADE,   5,5,1,6,3,2},
    {"Nocturnip",  ELEM_SHADE,   7,5,4,1,0,1},
    {"Wisplet",    ELEM_SHADE,  10,5,7,1,1,1},
    {"Hollowisp",  ELEM_SHADE,  10,3,7,1,2,2},
    {"Grimlynx",   ELEM_SHADE,   1,3,6,1,3,2},
    {"Dreadmane",  ELEM_SHADE,   4,3,6,1,0,3},

    {"Prismite",   ELEM_CRYSTAL,14,5,5,4,1,1},
    {"Crystail",   ELEM_CRYSTAL, 2,5,5,4,2,1},
    {"Lustral",    ELEM_CRYSTAL, 0,4,7,4,3,1},
    {"Shardwing",  ELEM_CRYSTAL, 3,5,1,5,0,2},
    {"Opalisk",    ELEM_CRYSTAL,12,3,5,4,1,2},
    {"Radiantle",  ELEM_CRYSTAL, 6,4,2,4,2,2},
    {"Quartzleon", ELEM_CRYSTAL, 4,3,6,4,3,3},
    {"Starflare",  ELEM_CRYSTAL,14,4,7,5,0,3}
};

/* The first 64 are authored anchor species. The remaining original species are
   assembled from fixed, distinct morphology combinations rather than palette swaps.
   Their four-letter lead + root + two-letter ending creates reproducible names. */
static SupremonSpecies generatedSpecies;
static char generatedSpeciesName[20];

static const char *speciesNameLeads[9] = {
    "AERO","BRAM","CALA","DUSK","ELDA","FENN","GLIM","HILO","IRIS"
};
static const char *speciesNameRoots[16] = {
    "bloom","crest","drift","flare","gale","husk","jolt","knoll",
    "lume","mire","nib","opal","pelt","quill","rift","shard"
};
static const char *speciesNameEnds[2] = {"en","or"};

static const SupremonSpecies *speciesAt(int idx) {
    int n, k, pos=0, lead, root, ending;
    if (idx < 0) idx=0;
    if (idx < 64) return &baseSupremonSpecies[idx];
    if (idx >= SUPREMON_SPECIES_COUNT) idx=SUPREMON_SPECIES_COUNT-1;
    n=idx-64; lead=n/32; root=(n/2)%16; ending=n%2;
    if (lead>8) lead=8;
    for (k=0; speciesNameLeads[lead][k] && pos<18; ++k)
        generatedSpeciesName[pos++]=speciesNameLeads[lead][k];
    for (k=0; speciesNameRoots[root][k] && pos<18; ++k)
        generatedSpeciesName[pos++]=speciesNameRoots[root][k];
    for (k=0; speciesNameEnds[ending][k] && pos<18; ++k)
        generatedSpeciesName[pos++]=speciesNameEnds[ending][k];
    generatedSpeciesName[pos]='\\0';
    generatedSpecies.name=generatedSpeciesName;
    generatedSpecies.element=(unsigned char)(idx%8);
    generatedSpecies.body=(unsigned char)(n%16);
    generatedSpecies.head=(unsigned char)((n/16)%6);
    generatedSpecies.extra=(unsigned char)(3+(n/96));
    generatedSpecies.tail=(unsigned char)((n*5+idx)%7);
    generatedSpecies.pattern=(unsigned char)((n+n/4)%4);
    generatedSpecies.scale=(unsigned char)(1+(n/17)%3);
    generatedSpecies.variant=(unsigned char)(1+(n%7));
    return &generatedSpecies;
}

/* Eight encounter anchors per habitat. High-level areas can also discover the
   generated species above, so every index in the 329-entry Codex is obtainable. */
static const unsigned char encounterPools[HABITAT_COUNT][8] = {
    {0,1,4,8,12,16,20,24},       /* meadow */
    {0,1,2,3,4,5,6,7},           /* forest */
    {16,17,18,19,20,21,22,23},   /* water */
    {32,33,34,35,36,37,38,39},   /* rock */
    {8,9,10,11,12,13,14,15},    /* hot */
    {24,25,26,27,28,29,30,31},   /* snow */
    {48,49,50,51,52,53,54,55},  /* marsh */
    {24,31,39,40,43,47,56,63},  /* sky */
    {32,36,38,48,51,54,60,62}   /* cave */
};
#endif

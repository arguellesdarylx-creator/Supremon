#include <gba.h>
#include "trainer_sprite.h"
#include "world.h"
#include "supremon_species.h"

#define W 240
#define H 160
#define TILE 8

/* Draw off-screen in EWRAM, then copy to Mode 3 VRAM during VBlank. */
static u16 backBuffer[H][W] __attribute__((section(".ewram"), aligned(4)));

enum { MODE_FIELD = 0, MODE_BATTLE, MODE_STARTER, MODE_DEX, MODE_WORLD_MAP };
static int gameMode = MODE_FIELD;
static int mapId = MAP_LUMEN_TOWN;
static int px = 120, py = 137, walkFrame = 0, tick = 0;
static int starterChosen = 0, starterPick = 0;
static int wildSpecies = 0, battleState = 0, orbCount = 12;
static int owned[SUPREMON_SPECIES_COUNT];
static int ownedCount = 0, dexIndex = 0, grassSteps = 0;
static unsigned int randomState = 0x51A7B1EUL;

static const u16 terrainPalette[16] = {
    RGB5(0,0,0), RGB5(12,25,9), RGB5(16,29,11), RGB5(8,21,7),
    RGB5(19,31,12), RGB5(23,18,10), RGB5(27,22,14), RGB5(23,23,21),
    RGB5(28,28,26), RGB5(4,14,25), RGB5(13,25,31), RGB5(31,12,20),
    RGB5(31,28,13), RGB5(31,31,28), RGB5(24,12,31), RGB5(5,18,7)
};
static const u16 typeColor[8] = {
    RGB5(11,25,7), RGB5(31,12,3), RGB5(5,19,31), RGB5(25,27,30),
    RGB5(19,14,9), RGB5(31,27,4), RGB5(19,10,25), RGB5(17,27,31)
};
static const u16 typeShade[8] = {
    RGB5(4,14,5), RGB5(19,4,2), RGB5(2,9,21), RGB5(13,18,23),
    RGB5(9,7,5), RGB5(19,13,2), RGB5(8,4,13), RGB5(7,14,23)
};
static const u16 typeLight[8] = {
    RGB5(23,31,12), RGB5(31,23,6), RGB5(19,29,31), RGB5(31,31,31),
    RGB5(29,25,17), RGB5(31,31,17), RGB5(28,20,31), RGB5(31,31,31)
};

static void rect(int x, int y, int w, int h, u16 c) {
    int yy, xx;
    if (w <= 0 || h <= 0) return;
    for (yy = y; yy < y + h; ++yy)
        for (xx = x; xx < x + w; ++xx)
            if (xx >= 0 && xx < W && yy >= 0 && yy < H)
                backBuffer[yy][xx] = c;
}
static void putPixel(int x, int y, u16 c) {
    if (x >= 0 && x < W && y >= 0 && y < H) backBuffer[y][x] = c;
}
static void line(int x0, int y0, int x1, int y1, u16 c) {
    int dx = x1 > x0 ? x1-x0 : x0-x1, sx = x0 < x1 ? 1 : -1;
    int dy = y0 > y1 ? y1-y0 : y0-y1, sy = y0 < y1 ? 1 : -1;
    int err = dx + dy;
    for (;;) {
        putPixel(x0, y0, c);
        if (x0 == x1 && y0 == y1) break;
        { int e2 = 2 * err;
          if (e2 >= dy) { err += dy; x0 += sx; }
          if (e2 <= dx) { err += dx; y0 += sy; } }
    }
}
static void ellipse(int cx, int cy, int rx, int ry, u16 color) {
    int x, y, rx2, ry2;
    if (rx < 1 || ry < 1) return;
    rx2 = rx * rx; ry2 = ry * ry;
    for (y = -ry; y <= ry; ++y)
        for (x = -rx; x <= rx; ++x)
            if (x*x*ry2 + y*y*rx2 <= rx2*ry2)
                putPixel(cx+x, cy+y, color);
}
static void ellipseOutline(int cx, int cy, int rx, int ry, u16 color) {
    int x, y, rx2 = rx*rx, ry2 = ry*ry, outer, inner;
    for (y = -ry; y <= ry; ++y) for (x = -rx; x <= rx; ++x) {
        outer = x*x*ry2 + y*y*rx2;
        inner = (rx > 1 && ry > 1) ?
            (x*x*(ry-1)*(ry-1) + y*y*(rx-1)*(rx-1)) : -1;
        if (outer <= rx2*ry2 && (inner > (rx-1)*(rx-1)*(ry-1)*(ry-1) || inner < 0))
            putPixel(cx+x, cy+y, color);
    }
}
static void triangle(int x1, int y1, int x2, int y2, int x3, int y3, u16 color) {
    int miny = y1, maxy = y1, y, x, minx, maxx;
    if (y2 < miny) miny = y2;
    if (y3 < miny) miny = y3;
    if (y2 > maxy) maxy = y2;
    if (y3 > maxy) maxy = y3;
    minx = x1; maxx = x1;
    if (x2 < minx) minx = x2;
    if (x3 < minx) minx = x3;
    if (x2 > maxx) maxx = x2;
    if (x3 > maxx) maxx = x3;
    for (y = miny; y <= maxy; ++y) {
        for (x = minx; x <= maxx; ++x) {
            int d1 = (x-x1)*(y2-y1) - (y-y1)*(x2-x1);
            int d2 = (x-x2)*(y3-y2) - (y-y2)*(x3-x2);
            int d3 = (x-x3)*(y1-y3) - (y-y3)*(x1-x3);
            if ((d1 >= 0 && d2 >= 0 && d3 >= 0) ||
                (d1 <= 0 && d2 <= 0 && d3 <= 0)) putPixel(x,y,color);
        }
    }
}

/* Compact 3x5 uppercase font for map labels, dialogue and the creature index. */
static const unsigned char font3x5[42][5] = {
    {2,5,7,5,5},{6,5,6,5,6},{3,4,4,4,3},{6,5,5,5,6},
    {7,4,6,4,7},{7,4,6,4,4},{3,4,5,5,3},{5,5,7,5,5},
    {7,2,2,2,7},{1,1,1,5,2},{5,5,6,5,5},{4,4,4,4,7},
    {5,7,7,5,5},{5,7,7,7,5},{2,5,5,5,2},{6,5,6,4,4},
    {2,5,5,3,1},{6,5,6,5,5},{3,4,2,1,6},{7,2,2,2,2},
    {5,5,5,5,7},{5,5,5,5,2},{5,5,7,7,5},{5,5,2,5,5},
    {5,5,2,2,2},{7,1,2,4,7},
    {2,5,5,5,2},{2,6,2,2,7},{6,1,2,4,7},{6,1,2,1,6},
    {5,5,7,1,1},{7,4,6,1,6},{3,4,6,5,2},{7,1,2,2,2},
    {3,5,3,5,3},{3,5,7,1,6},
    {0,0,0,7,0},{0,2,0,2,0},{2,2,2,0,2},{1,2,4,0,0},
    {0,0,0,0,2},{0,0,0,0,1}
};
static int glyphIndex(char c) {
    if (c >= 'a' && c <= 'z') c = (char)(c - 'a' + 'A');
    if (c >= 'A' && c <= 'Z') return c - 'A';
    if (c >= '0' && c <= '9') return 26 + c - '0';
    if (c == '-') return 36;
    if (c == ':') return 37;
    if (c == '!') return 38;
    if (c == '/') return 39;
    if (c == '?') return 40;
    if (c == '.') return 41;
    return -1;
}
static void drawTextN(int x, int y, const char *s, u16 color, int limit) {
    int i, row, col, glyph, px0 = x, shown = 0;
    if (!s) return;
    for (i = 0; s[i] && shown < limit; ++i) {
        glyph = glyphIndex(s[i]);
        if (s[i] == ' ') { px0 += 4; ++shown; continue; }
        if (glyph >= 0) {
            for (row = 0; row < 5; ++row)
                for (col = 0; col < 3; ++col)
                    if (font3x5[glyph][row] & (1 << (2-col)))
                        putPixel(px0+col, y+row, color);
        }
        px0 += 4;
        ++shown;
    }
}
static void drawText(int x, int y, const char *s, u16 color) {
    drawTextN(x, y, s, color, 56);
}
static unsigned int randomNext(void) {
    randomState = randomState * 1664525UL + 1013904223UL;
    return (randomState >> 16) & 0xffffU;
}

static u16 grassColor(int biome) {
    switch (biome) {
    case BIOME_FOREST: return RGB5(5,18,7);
    case BIOME_COAST: return RGB5(24,24,13);
    case BIOME_STONE: return RGB5(14,17,19);
    case BIOME_HOT: return RGB5(20,13,8);
    case BIOME_SNOW: return RGB5(23,28,30);
    case BIOME_MARSH: return RGB5(6,17,13);
    case BIOME_CITY: return RGB5(13,23,12);
    case BIOME_CAVE: return RGB5(6,8,12);
    default: return RGB5(13,25,8);
    }
}
static void ground(int id) {
    int x, y, seed = id * 23 + 7;
    u16 base = grassColor(worldMaps[id].biome);
    rect(0,0,W,H,base);
    for (y = 4; y < H; y += 7) {
        for (x = (y*3+seed)%11; x < W; x += 13) {
            int v = (x*7 + y*11 + seed) % 9;
            u16 c = base;
            if (worldMaps[id].biome == BIOME_SNOW)
                c = (v % 3) ? RGB5(28,31,31) : RGB5(16,23,27);
            else if (worldMaps[id].biome == BIOME_COAST)
                c = (v % 3) ? RGB5(27,26,16) : RGB5(20,22,13);
            else if (worldMaps[id].biome == BIOME_STONE || worldMaps[id].biome == BIOME_CAVE)
                c = (v % 3) ? RGB5(18,20,21) : RGB5(9,12,15);
            else if (worldMaps[id].biome == BIOME_HOT)
                c = (v % 3) ? RGB5(25,15,8) : RGB5(10,8,7);
            else c = (v % 3) ? RGB5(18,29,10) : RGB5(7,20,8);
            putPixel(x,y,c);
            if ((x+seed)%5==0) putPixel(x+1,y+2,c);
        }
    }
}
static void dirtPath(int x, int y, int w, int h, int id) {
    int xx, yy, seed=id*17+3;
    rect(x,y,w,h,RGB5(23,17,10));
    for (yy=y+2; yy<y+h-1; yy+=6)
        for (xx=x+2+((yy+seed)%7); xx<x+w-1; xx+=9) {
            u16 c=((xx*3+yy+seed)%4==0)?RGB5(28,22,14):RGB5(26,20,12);
            putPixel(xx,yy,c);
            if ((xx+yy)%3==0) putPixel(xx+2,yy+1,c);
        }
}
static void roadLinks(int id) {
    const WorldMap *m = &worldMaps[id];
    if (m->north >= 0) dirtPath(108,0,24,80,id);
    if (m->south >= 0) dirtPath(108,80,24,80,id+1);
    if (m->west >= 0) dirtPath(0,68,120,24,id+2);
    if (m->east >= 0) dirtPath(120,68,120,24,id+3);
}
static void flower(int x, int y, u16 petal) {
    putPixel(x,y,RGB5(31,26,5));
    putPixel(x-1,y,petal); putPixel(x+1,y,petal);
    putPixel(x,y-1,petal); putPixel(x,y+1,petal);
}
static void tree(int x, int y, int biome) {
    u16 dark = (biome == BIOME_SNOW) ? RGB5(8,13,17) : RGB5(3,13,5);
    u16 leaf = (biome == BIOME_SNOW) ? RGB5(9,19,24) :
               (biome == BIOME_HOT) ? RGB5(11,16,5) : RGB5(4,22,7);
    rect(x+6,y+17,7,13,RGB5(17,10,4));
    rect(x+2,y+11,16,9,dark);
    ellipse(x+9,y+10,11,12,leaf);
    ellipse(x+7,y+5,7,9,(biome == BIOME_SNOW)?RGB5(17,25,29):RGB5(7,26,9));
    putPixel(x+5,y+4,(biome == BIOME_SNOW)?RGB5(30,31,31):RGB5(14,29,12));
    putPixel(x+13,y+9,(biome == BIOME_SNOW)?RGB5(24,29,31):RGB5(9,29,11));
}
static void bush(int x, int y, u16 c) {
    ellipse(x,y,9,6,c); ellipse(x-5,y-1,5,4,c); ellipse(x+5,y-2,5,4,c);
    putPixel(x-3,y-2,RGB5(17,29,10)); putPixel(x+2,y+1,RGB5(15,28,9));
}
static void rock(int x, int y, int size, u16 c) {
    triangle(x-size,y+size/2,x-size/2,y-size/2,x+size,y+size/2,c);
    line(x-size/2,y-size/2,x+size/2,y-size/2,RGB5(28,28,26));
    line(x+size/2,y-size/2,x+size,y+size/2,RGB5(7,8,9));
}
static void pond(int x, int y, int rx, int ry) {
    ellipse(x,y,rx+4,ry+3,RGB5(6,14,7));
    ellipse(x,y,rx,ry,RGB5(4,13,23));
    ellipse(x-2,y-2,rx-4,ry-4,RGB5(6,20,30));
    line(x-rx/2,y-ry/3,x+rx/4,y-ry/3,RGB5(18,29,31));
    line(x+2,y+ry/3,x+rx/2,y+ry/3,RGB5(12,24,29));
}
static void house(int x, int y, int w, int wallH, int roof) {
    int i;
    rect(x+3,y+wallH+9,w-6,4,RGB5(7,10,7));
    rect(x,y+10,w,wallH,RGB5(24,20,13));
    rect(x+3,y+13,w-6,wallH-5,RGB5(29,26,19));
    rect(x-3,y+6,w+6,8,RGB5(10,4,6));
    rect(x,y+2,w,10,roof);
    for (i=5;i<w-4;i+=7) {
        line(x+i,y+3,x+i-2,y+10,RGB5(25,11,10));
        putPixel(x+i+1,y+6,RGB5(8,4,6));
    }
    rect(x+w/2-4,y+wallH-1,8,13,RGB5(11,6,5));
    rect(x+w/2-2,y+wallH+2,4,8,RGB5(20,12,6));
    rect(x+6,y+17,8,7,RGB5(5,16,23));
    rect(x+7,y+18,6,5,RGB5(13,25,29));
    rect(x+w-14,y+17,8,7,RGB5(5,16,23));
    rect(x+w-13,y+18,6,5,RGB5(13,25,29));
    putPixel(x+8,y+19,RGB5(29,28,20));
    putPixel(x+w-12,y+19,RGB5(29,28,20));
}
static void signboard(int x, int y, const char *label, u16 trim) {
    rect(x+6,y+10,3,9,RGB5(17,10,4));
    rect(x,y,16,10,RGB5(12,7,4));
    rect(x+1,y+1,14,7,trim);
    drawTextN(x+3,y+2,label,RGB5(29,27,19),3);
}
static void npc(int x, int y, u16 coat, int hair) {
    int step = (tick >= 4) ? walkFrame : 0;
    ellipse(x,y+11,5,2,RGB5(5,10,6));
    rect(x-3,y-4,6,7,RGB5(26,18,12));
    rect(x-4,y-6,8,3,hair?RGB5(6,5,8):RGB5(18,12,6));
    putPixel(x-1,y-1,RGB5(2,3,4)); putPixel(x+2,y-1,RGB5(2,3,4));
    rect(x-4,y+2,8,7,coat);
    rect(x-5,y+3-step,2,6,RGB5(24,17,12));
    rect(x+4,y+3+step,2,6,RGB5(24,17,12));
    rect(x-3-step,y+9,2,4,RGB5(4,5,8)); rect(x+1+step,y+9,2,4,RGB5(4,5,8));
}
static void tallGrass(int x, int y, int w, int h, int tint) {
    int xx;
    u16 base = tint ? RGB5(6,21,7) : RGB5(7,24,8);
    rect(x,y,w,h,base);
    for (xx=x+2;xx<x+w-2;xx+=5) {
        int top = y+2+((xx*7+y)%7);
        line(xx,y+h-2,xx-1,top,RGB5(4,17,6));
        line(xx+1,y+h-2,xx+2,top+2,(tint?RGB5(14,27,7):RGB5(17,30,8)));
        if ((xx+y)%3==0) putPixel(xx+2,top+2,RGB5(23,31,10));
    }
}
static void windmill(int x, int y) {
    rect(x+8,y+10,13,30,RGB5(22,21,16));
    triangle(x+5,y+11,x+14,y-1,x+24,y+11,RGB5(24,10,7));
    ellipse(x+15,y+12,3,3,RGB5(26,23,14));
    line(x+15,y+12,x+15,y-4,RGB5(23,23,19));
    line(x+15,y+12,x+29,y+20,RGB5(23,23,19));
    line(x+15,y+12,x+3,y+23,RGB5(23,23,19));
    line(x+15,y+12,x+2,y+2,RGB5(23,23,19));
}
static void crystal(int x, int y, int h, u16 c) {
    triangle(x,y-h,x-h/2,y,x+h/2,y,c);
    line(x,y-h,x,y,RGB5(29,31,31));
    line(x,y-h/2,x+h/2,y,RGB5(9,18,24));
}
static void drawTallGrassAreas(int id) {
    if (id==MAP_LUMEN_TOWN || id==MAP_PEBBLEBROOK_VILLAGE ||
        id==MAP_HIGHVALE_CITY) return;
    tallGrass(17,18,49,28,id%2);
    tallGrass(171,111,49,27,(id+1)%2);
    if (id==MAP_ROUTE1_MEADOWPATH || id==MAP_FERNROOT_VALE ||
        id==MAP_MOONLIT_MARSH || id==MAP_DUSKFEN_TRAIL)
        tallGrass(42,105,38,22,1);
}
static void landmark(int id) {
    int i;
    switch (id) {
    case MAP_CRYSTAL_LAKE:
        pond(172,37,42,24); crystal(155,30,12,RGB5(14,27,31));
        crystal(190,40,9,RGB5(20,28,31)); rock(200,61,5,RGB5(15,18,19));
        flower(49,39,RGB5(25,23,4)); flower(62,52,RGB5(30,15,23)); break;
    case MAP_MOONSHARD_FOREST:
        tree(18,14,BIOME_FOREST); tree(57,28,BIOME_FOREST);
        tree(190,14,BIOME_FOREST); tree(205,108,BIOME_FOREST);
        crystal(158,38,17,RGB5(14,23,29)); crystal(184,45,10,RGB5(21,27,30)); break;
    case MAP_SKYGLASS_RUINS:
        for (i=0;i<4;i++) {
            rect(22+i*18,25+(i%2)*5,8,34,RGB5(19,20,18));
            rect(20+i*18,22+(i%2)*5,12,4,RGB5(26,27,23));
            line(24+i*18,28,24+i*18,52,RGB5(27,27,23));
        }
        crystal(183,29,22,RGB5(17,27,31)); crystal(202,49,12,RGB5(20,25,31)); break;
    case MAP_HIGHVALE_CITY:
        house(17,15,46,25,RGB5(15,8,9)); house(176,15,45,25,RGB5(15,8,9));
        house(18,109,46,24,RGB5(17,8,8)); ellipse(165,40,10,10,RGB5(5,14,22));
        ellipse(165,40,6,6,RGB5(11,24,29)); line(160,37,171,37,RGB5(29,29,24)); break;
    case MAP_FROSTFANG_PEAK:
        triangle(18,99,50,20,86,99,RGB5(10,18,24));
        triangle(29,69,50,28,67,69,RGB5(27,30,31));
        triangle(156,100,190,12,225,100,RGB5(11,19,25));
        triangle(176,55,190,17,205,55,RGB5(28,31,31));
        rock(88,111,7,RGB5(19,24,27)); rock(174,119,6,RGB5(20,25,28)); break;
    case MAP_PEBBLEBROOK_VILLAGE:
        house(18,17,46,24,RGB5(19,8,8)); house(171,16,46,25,RGB5(17,8,9));
        pond(121,37,19,12); rock(102,48,4,RGB5(18,19,18)); break;
    case MAP_PETALWOOD_GROVE:
        tree(14,13,BIOME_FOREST); tree(44,24,BIOME_FOREST); tree(190,13,BIOME_FOREST);
        tree(202,103,BIOME_FOREST); tree(158,20,BIOME_FOREST);
        for (i=0;i<8;i++) flower(36+i*14,45+(i%3)*8,(i%2)?RGB5(28,12,26):RGB5(31,21,5));
        break;
    case MAP_WINDMILL_RISE:
        windmill(170,27); bush(48,42,RGB5(9,22,7)); bush(72,31,RGB5(13,26,8));
        for (i=0;i<7;i++) line(17+i*8,39,20+i*8,29+(i%3)*4,RGB5(19,27,8));
        break;
    case MAP_EMBERPASS:
        rock(28,35,14,RGB5(17,11,8)); rock(57,25,18,RGB5(20,12,8));
        rock(190,35,17,RGB5(17,10,8)); rock(210,55,14,RGB5(22,13,8));
        line(166,20,177,36,RGB5(31,9,2)); line(177,36,171,53,RGB5(31,17,3));
        line(34,105,40,118,RGB5(31,10,2)); break;
    case MAP_SUNSPIRE_SHRINE:
        house(165,25,44,28,RGB5(19,8,10));
        triangle(160,29,186,6,214,29,RGB5(26,17,8));
        rect(177,50,18,8,RGB5(17,14,11)); crystal(62,31,17,RGB5(23,27,31));
        rect(35,30,7,29,RGB5(22,21,17)); rect(32,27,13,4,RGB5(28,24,15));
        break;
    case MAP_WHISPER_GROVE:
        tree(12,12,BIOME_FOREST); tree(42,19,BIOME_FOREST); tree(189,15,BIOME_FOREST);
        tree(200,104,BIOME_FOREST); tree(158,20,BIOME_FOREST);
        rect(157,43,39,9,RGB5(18,11,6)); rect(160,40,35,4,RGB5(22,14,8));
        for (i=0;i<5;i++) {
            putPixel(161+i*7,38+(i%2)*2,RGB5(27,27,15));
        }
        break;
    case MAP_ROUTE1_MEADOWPATH:
        signboard(40,43,"ROUTE",RGB5(17,24,15));
        for (i=0;i<10;i++) flower(26+i*19,35+(i%3)*8,(i%2)?RGB5(29,13,23):RGB5(31,23,4));
        bush(192,38,RGB5(7,23,7)); break;
    case MAP_SUNFIELD_CROSSING:
        pond(37,36,20,31); rect(27,14,19,46,RGB5(17,10,5));
        for (i=0;i<5;i++) rect(28,17+i*8,17,3,RGB5(24,16,9));
        line(25,17,25,52,RGB5(29,21,12)); line(48,17,48,52,RGB5(29,21,12));
        flower(177,34,RGB5(31,12,24)); flower(194,43,RGB5(31,23,4)); break;
    case MAP_TIDEGLASS_COAST:
        rect(177,12,63,48,RGB5(5,16,26)); rect(184,15,56,41,RGB5(6,22,30));
        line(190,23,207,23,RGB5(17,29,31)); line(214,40,229,40,RGB5(15,27,31));
        rock(160,54,8,RGB5(17,18,15)); flower(43,43,RGB5(31,24,8)); break;
    case MAP_SALTGLASS_BEACH:
        rect(0,17,240,34,RGB5(27,26,17)); rect(0,17,240,3,RGB5(23,24,17));
        rect(0,22,16,25,RGB5(8,19,28)); rect(224,22,16,25,RGB5(7,18,27));
        for (i=0;i<8;i++) { putPixel(20+i*23,37+(i%3)*6,RGB5(30,29,22)); putPixel(24+i*23,40+(i%3)*6,RGB5(21,25,28)); }
        break;
    case MAP_MOONLIT_MARSH:
        pond(40,35,24,17); pond(197,38,21,14);
        for (i=0;i<5;i++) { ellipse(74+i*20,35+(i%2)*10,5,8,RGB5(13,21,13)); putPixel(73+i*20,31+(i%2)*10,RGB5(26,27,9)); }
        break;
    case MAP_LUMEN_TOWN:
        house(17,14,47,27,RGB5(20,8,8)); house(155,14,47,27,RGB5(18,8,9));
        house(17,106,47,25,RGB5(17,7,8)); house(155,106,47,25,RGB5(20,8,8));
        rect(70,106,31,20,RGB5(12,24,8)); rect(74,110,23,12,RGB5(17,28,10));
        pond(202,69,10,7); signboard(76,48,"LAB",RGB5(18,21,24));
        flower(71,132,RGB5(30,12,24)); flower(91,136,RGB5(31,22,4));
        npc(91,99,RGB5(25,9,15),1); npc(143,99,RGB5(7,20,12),0); break;
    case MAP_AMBERWAY:
        tree(18,16,BIOME_MEADOW); tree(53,30,BIOME_MEADOW); tree(190,15,BIOME_MEADOW);
        tree(205,109,BIOME_MEADOW); rock(72,39,7,RGB5(20,16,9)); rock(170,38,9,RGB5(22,18,10));
        for (i=0;i<7;i++) flower(26+i*28,42+(i%3)*7,RGB5(31,17,5));
        break;
    case MAP_ASHEN_CRATER:
        ellipse(183,38,37,25,RGB5(10,8,8)); ellipse(183,37,27,17,RGB5(26,11,3));
        ellipse(183,37,18,10,RGB5(31,19,2)); ellipse(183,37,11,5,RGB5(13,8,7));
        rock(25,36,13,RGB5(15,12,11)); rock(57,43,10,RGB5(19,13,10)); break;
    case MAP_CINDER_WASTES:
        rock(31,29,15,RGB5(18,13,9)); rock(59,47,8,RGB5(22,16,10));
        rock(192,32,16,RGB5(16,12,10)); rock(207,47,8,RGB5(22,16,10));
        line(22,52,47,47,RGB5(27,16,8)); line(181,58,214,54,RGB5(26,16,9)); break;
    case MAP_MOSSBELL_HOLLOW:
        for (i=0;i<5;i++) {
            rect(28+i*38,34+(i%2)*8,5,16,RGB5(17,13,8));
            ellipse(31+i*38,32+(i%2)*8,13,8,(i%2)?RGB5(22,10,24):RGB5(24,12,18));
            putPixel(28+i*38,30+(i%2)*8,RGB5(31,25,31));
            putPixel(34+i*38,32+(i%2)*8,RGB5(31,25,30));
        }
        break;
    case MAP_FERNROOT_VALE:
        tree(18,15,BIOME_FOREST); tree(194,14,BIOME_FOREST); tree(205,109,BIOME_FOREST);
        pond(65,35,22,15); flower(37,46,RGB5(29,12,24)); flower(82,49,RGB5(31,22,5));
        bush(171,36,RGB5(8,22,7)); break;
    case MAP_DUSKFEN_TRAIL:
        pond(47,33,24,17); pond(191,37,25,15);
        for (i=0;i<7;i++) line(20+i*29,48,26+i*29,41+(i%2)*5,RGB5(13,22,13));
        flower(81,33,RGB5(22,19,31)); flower(159,48,RGB5(22,19,31)); break;
    case MAP_MAGMA_CAVES:
        ellipse(177,39,35,26,RGB5(2,3,4)); ellipse(177,42,24,18,RGB5(8,8,10));
        ellipse(177,45,13,9,RGB5(27,10,2)); ellipse(177,45,7,4,RGB5(31,22,3));
        rock(131,52,12,RGB5(12,12,14)); crystal(67,37,15,RGB5(15,23,29));
        break;
    case MAP_STARFALL_OBSERVATORY:
        rect(173,20,35,37,RGB5(18,19,22)); rect(181,13,19,9,RGB5(22,23,26));
        ellipse(190,18,11,4,RGB5(25,26,27)); line(186,18,204,9,RGB5(29,27,20));
        line(202,10,214,6,RGB5(29,29,26));
        for (i=0;i<9;i++) putPixel(20+i*23,25+(i%4)*7,RGB5(31,31,27));
        crystal(66,43,18,RGB5(16,25,31)); break;
    }
}
static void drawWorld(int id, int x, int y, int frame) {
    int i;
    ground(id);
    roadLinks(id);
    /* Route-local decorations vary by map, rather than stamping the same town screen. */
    if (id!=MAP_LUMEN_TOWN && id!=MAP_HIGHVALE_CITY && id!=MAP_PEBBLEBROOK_VILLAGE) {
        if (id%3!=0) tree(11,15,worldMaps[id].biome);
        if (id%4!=1) tree(208,17,worldMaps[id].biome);
        if (id%3==1) tree(17,113,worldMaps[id].biome);
        if (id%4==2) tree(210,113,worldMaps[id].biome);
        if (id%5==0) rock(78,38,6,RGB5(17,19,15));
    }
    landmark(id);
    drawTallGrassAreas(id);
    if (id==MAP_ROUTE1_MEADOWPATH || id==MAP_SUNFIELD_CROSSING || id==MAP_AMBERWAY)
        signboard(49,98,"ROUTE",RGB5(19,22,15));
    if (id!=MAP_LUMEN_TOWN && id!=MAP_HIGHVALE_CITY && id!=MAP_PEBBLEBROOK_VILLAGE &&
        id%4==1) npc(78,98,RGB5(23,12,18),1);
    if (id==MAP_ROUTE1_MEADOWPATH) npc(174,98,RGB5(8,18,21),0);
    /* Keep the traveler on top of grass, signs and scenery. */
    for (i=0;i<TRAINER_H;i++) {
        int sx;
        for (sx=0;sx<TRAINER_W;sx++) {
            unsigned char p=trainerPixels[i][sx];
            if (p) {
                int dx=sx, dy=i;
                if (frame && i>=TRAINER_H-9 && i<TRAINER_H-3) {
                    dy += (i&1) ? 1 : -1;
                    if (sx<TRAINER_W/2) dx--; else if (sx>TRAINER_W/2) dx++;
                }
                putPixel(x-TRAINER_W/2+dx, y-(TRAINER_H-14)+dy, trainerPalette[p]);
            }
        }
    }
}
static void playerMarker(int x, int y, u16 c) {
    triangle(x,y-5,x-4,y+2,x+4,y+2,c);
}
static void drawWorldMap(void) {
    int row,col,id,x,y,cw=35,ch=16;
    rect(0,0,W,H,RGB5(2,4,6));
    rect(18,12,204,136,RGB5(7,12,15));
    rect(20,14,200,144,RGB5(12,18,18));
    drawText(88,20,"AURELIA",RGB5(29,30,27));
    for (row=0;row<5;row++) for (col=0;col<5;col++) {
        id=worldGrid[row][col]; x=30+col*cw; y=35+row*ch;
        rect(x,y,cw-2,ch-2,(id==mapId)?RGB5(24,19,8):
             (worldMaps[id].biome==BIOME_COAST)?
                 RGB5(7,15,22):RGB5(9+(id%4),14+(id%5),10+(id%3)));
        rect(x,y,cw-2,1,RGB5(24,25,21)); rect(x,y,1,ch-2,RGB5(24,25,21));
        drawTextN(x+3,y+5,worldMaps[id].name,RGB5(27,29,25),7);
        if (id==mapId) playerMarker(x+cw-7,y+7,RGB5(31,12,12));
        if (id==MAP_LUMEN_TOWN) putPixel(x+cw-5,y+4,RGB5(31,10,10));
    }
    drawText(30,125,"SELECT OR B TO CLOSE",RGB5(23,25,24));
}
static void drawBattleCreature(int idx, int cx, int cy) {
    const SupremonSpecies *s;
    int body, size, cX, cY, x, k;
    u16 base, shade, light, outline=RGB5(2,3,5);
    if (idx<0 || idx>=SUPREMON_SPECIES_COUNT) idx=0;
    s=speciesAt(idx); body=s->body; size=9+s->scale*2+(s->variant%3);
    cX=cx; cY=cy; base=typeColor[s->element]; shade=typeShade[s->element]; light=typeLight[s->element];
    ellipse(cx,cy+27,22+s->scale*2,4,RGB5(4,8,8));
    /* Appendages and limbs are drawn first, so each creature has a readable silhouette. */
    if (body==1 || body==6 || body==12) {
        for (k=-1;k<=1;k+=2) {
            rect(cx+k*10-2,cy+10,4,14,shade);
            rect(cx+k*10-2,cy+20,5,4,outline);
        }
    }
    if (body==4 || body==9) {
        line(cx-6,cy+1,cx-17,cy+12,shade); line(cx+6,cy+1,cx+17,cy+12,shade);
        rect(cx-8,cy+13,5,13,shade); rect(cx+3,cy+13,5,13,shade);
    }
    if (body==5 || body==15) {
        for (k=-2;k<=2;k++) {
            line(cx+k*5,cy+2,cx+k*8,cy+13,outline);
            line(cx+k*5,cy+6,cx+k*9,cy+15,shade);
        }
    }
    switch(body) {
    case 0: ellipse(cx,cy+5,size,size-1,outline); ellipse(cx,cy+4,size-2,size-3,base); break;
    case 1: ellipse(cx-3,cy+7,17,10,outline); ellipse(cx-3,cy+6,15,8,base);
            ellipse(cx+12,cy-1,8,7,outline); ellipse(cx+12,cy-2,6,5,base); break;
    case 2:
        ellipse(cx-10,cy+11,10,8,outline); ellipse(cx-10,cy+10,8,6,base);
        ellipse(cx,cy+4,10,8,outline); ellipse(cx,cy+3,8,6,base);
        ellipse(cx+9,cy-3,8,7,outline); ellipse(cx+9,cy-4,6,5,base); break;
    case 3:
        ellipse(cx,cy+5,13,14,outline); ellipse(cx,cy+4,11,12,base);
        triangle(cx-7,cy+1,cx-24,cy-8,cx-15,cy+12,outline);
        triangle(cx-7,cy+1,cx-21,cy-6,cx-14,cy+9,base);
        triangle(cx+7,cy+1,cx+24,cy-8,cx+15,cy+12,outline);
        triangle(cx+7,cy+1,cx+21,cy-6,cx+14,cy+9,base);
        ellipse(cx+10,cy-7,6,6,outline); ellipse(cx+10,cy-7,4,4,base);
        triangle(cx+13,cy-5,cx+23,cy-3,cx+13,cy,light); break;
    case 4:
        ellipse(cx,cy+4,12,16,outline); ellipse(cx,cy+3,10,14,base);
        ellipse(cx,cy-12,8,8,outline); ellipse(cx,cy-12,6,6,base);
        rect(cx-8,cy+13,6,12,shade); rect(cx+2,cy+13,6,12,shade); break;
    case 5:
        for(k=-1;k<=1;k++) { ellipse(cx+k*8,cy+5-k*2,7,7,outline); ellipse(cx+k*8,cy+4-k*2,5,5,base); }
        ellipse(cx+13,cy-4,6,5,outline); ellipse(cx+13,cy-4,4,3,base); break;
    case 6:
        ellipse(cx,cy+8,17,10,outline); ellipse(cx,cy+7,15,8,base);
        ellipse(cx-1,cy+1,13,10,shade); ellipse(cx-1,cy,11,8,base);
        ellipse(cx+13,cy+1,6,6,outline); ellipse(cx+13,cy,4,4,base);
        for(k=-1;k<=1;k+=2) rect(cx+k*11-2,cy+12,4,9,shade);
        break;
    case 7:
        line(cx,cy+16,cx,cy-3,shade); line(cx-3,cy+13,cx-11,cy+4,shade);
        line(cx+3,cy+12,cx+12,cy+3,shade);
        ellipse(cx,cy-5,10,11,outline); ellipse(cx,cy-6,8,9,base);
        triangle(cx-4,cy+9,cx-20,cy+1,cx-10,cy+15,base);
        triangle(cx+4,cy+8,cx+20,cy-1,cx+11,cy+15,base); break;
    case 8:
        triangle(cx-13,cy+5,cx-25,cy-3,cx-23,cy+15,outline);
        triangle(cx-13,cy+5,cx-24,cy-1,cx-22,cy+12,base);
        ellipse(cx,cy+4,17,10,outline); ellipse(cx,cy+3,15,8,base);
        triangle(cx-1,cy-3,cx+8,cy-15,cx+8,cy-2,shade);
        ellipse(cx+11,cy-3,6,5,outline); ellipse(cx+11,cy-3,4,3,base); break;
    case 9:
        triangle(cx-15,cy+14,cx-11,cy-6,cx+8,cy-10,outline);
        triangle(cx-12,cy+11,cx-9,cy-4,cx+7,cy-7,base);
        rect(cx-6,cy-4,18,22,outline); rect(cx-4,cy-2,14,18,base);
        rect(cx-13,cy+4,8,12,shade); rect(cx+12,cy+4,8,12,shade); break;
    case 10:
        ellipse(cx,cy+1,13,15,outline); ellipse(cx,cy,11,13,base);
        triangle(cx-10,cy+9,cx-6,cy+25,cx,cy+15,base);
        triangle(cx+8,cy+9,cx+13,cy+23,cx+2,cy+14,base); break;
    case 11:
        triangle(cx-6,cy-1,cx-27,cy-18,cx-23,cy+10,outline);
        triangle(cx-6,cy-1,cx-25,cy-15,cx-21,cy+7,base);
        triangle(cx+6,cy-1,cx+27,cy-18,cx+23,cy+10,outline);
        triangle(cx+6,cy-1,cx+25,cy-15,cx+21,cy+7,base);
        ellipse(cx,cy+7,13,10,outline); ellipse(cx,cy+6,11,8,base);
        ellipse(cx+11,cy-3,7,6,outline); ellipse(cx+11,cy-3,5,4,base); break;
    case 12:
        rect(cx-3,cy-11,7,24,outline); rect(cx-1,cy-9,4,21,base);
        ellipse(cx,cy+9,15,8,outline); ellipse(cx,cy+8,13,6,base);
        ellipse(cx+2,cy-15,6,6,outline); ellipse(cx+2,cy-15,4,4,base);
        rect(cx-10,cy+12,4,11,shade); rect(cx+5,cy+12,4,11,shade); break;
    case 13:
        ellipse(cx-7,cy+3,9,9,outline); ellipse(cx-7,cy+2,7,7,base);
        ellipse(cx+6,cy+2,10,10,outline); ellipse(cx+6,cy+1,8,8,base);
        ellipse(cx,cy-7,9,9,outline); ellipse(cx,cy-7,7,7,base);
        ellipse(cx,cy+10,10,7,outline); ellipse(cx,cy+9,8,5,base); break;
    case 14:
        triangle(cx,cy-20,cx-15,cy+10,cx+14,cy+10,outline);
        triangle(cx,cy-17,cx-12,cy+8,cx+11,cy+8,base);
        triangle(cx-9,cy-2,cx-18,cy+10,cx-8,cy+8,shade);
        triangle(cx+8,cy-6,cx+18,cy+9,cx+7,cy+8,light); break;
    default:
        ellipse(cx,cy,12,11,outline); ellipse(cx,cy-1,10,9,base);
        for(k=-2;k<=2;k++) {
            line(cx+k*4,cy+7,cx+k*6,cy+19,shade);
            line(cx+k*4,cy+7,cx+k*7,cy+17,outline);
        }
        break;
    }
    /* Heads, horns and feelers differ per species record. */
    switch(s->head) {
    case 1: triangle(cx-7,cy-4,cx-10,cy-15,cx-2,cy-7,outline);
            triangle(cx+4,cy-7,cx+10,cy-16,cx+9,cy-3,outline); break;
    case 2: triangle(cx-8,cy-8,cx-13,cy-20,cx-2,cy-11,outline);
            triangle(cx+2,cy-10,cx+10,cy-20,cx+10,cy-7,outline); break;
    case 3: triangle(cx-3,cy-13,cx+1,cy-25,cx+5,cy-12,light); break;
    case 4: triangle(cx-6,cy-11,cx-12,cy-20,cx-1,cy-14,light);
            triangle(cx+1,cy-13,cx+9,cy-22,cx+8,cy-9,base); break;
    case 5: line(cx-4,cy-11,cx-9,cy-22,outline); line(cx+4,cy-11,cx+10,cy-22,outline);
            ellipse(cx-9,cy-22,2,2,light); ellipse(cx+10,cy-22,2,2,light); break;
    default: break;
    }
    /* Extra appendage classes: wing, shell, fin, petals, crystal, mane, halo. */
    switch(s->extra) {
    case 1:
        triangle(cx-5,cy,cx-26,cy-9,cx-20,cy+13,outline);
        triangle(cx-5,cy,cx-23,cy-6,cx-18,cy+10,light);
        triangle(cx+5,cy,cx+26,cy-9,cx+20,cy+13,outline);
        triangle(cx+5,cy,cx+23,cy-6,cx+18,cy+10,light); break;
    case 2: ellipse(cx,cy+1,13,8,outline); ellipse(cx,cy,11,6,shade);
            line(cx,cy-5,cx,cy+5,light); line(cx-7,cy-3,cx-7,cy+3,base); break;
    case 3:
        triangle(cx-9,cy+1,cx-20,cy-5,cx-17,cy+8,light);
        triangle(cx+9,cy+1,cx+20,cy-5,cx+17,cy+8,light); break;
    case 4:
        for(k=0;k<6;k++) {
            int ax=cx, ay=cy-9;
            if(k==0) triangle(ax-3,ay,ax,ay-11,ax+3,ay,light);
            if(k==1) triangle(ax-2,ay-1,ax-10,ay-8,ax-7,ay+2,light);
            if(k==2) triangle(ax+2,ay-1,ax+10,ay-8,ax+7,ay+2,light);
        } break;
    case 5:
        triangle(cx-9,cy+3,cx-16,cy-11,cx-1,cy-5,light);
        triangle(cx+4,cy+3,cx+13,cy-12,cx+10,cy+4,light); break;
    case 6:
        for(k=-2;k<=2;k++) triangle(cx+k*5,cy-6,cx+k*5-3,cy-14,cx+k*5+4,cy-11,light);
        break;
    case 7:
        ellipseOutline(cx,cy-12,15,3,light);
        putPixel(cx-14,cy-12,light); putPixel(cx+14,cy-12,light); break;
    default: break;
    }
    /* Tail shape is part of the silhouette rather than a recolor-only variation. */
    switch(s->tail) {
    case 1: line(cx-9,cy+9,cx-20,cy+8,outline); line(cx-20,cy+8,cx-22,cy-1,base);
            line(cx-22,cy-1,cx-16,cy-5,base); break;
    case 2: triangle(cx-11,cy+6,cx-25,cy,cx-23,cy+14,light); break;
    case 3: triangle(cx-8,cy+10,cx-20,cy+5,cx-18,cy+17,RGB5(31,10,2));
            triangle(cx-14,cy+10,cx-21,cy+6,cx-17,cy+14,RGB5(31,22,3)); break;
    case 4: triangle(cx-10,cy+8,cx-22,cy+3,cx-18,cy+15,light);
            line(cx-18,cy+6,cx-18,cy+13,shade); break;
    case 5: line(cx-9,cy+8,cx-20,cy+3,light); line(cx-20,cy+3,cx-17,cy+12,light);
            line(cx-17,cy+12,cx-24,cy+15,light); break;
    case 6: triangle(cx-12,cy+9,cx-22,cy+6,cx-20,cy+16,outline); break;
    default: break;
    }
    /* Eyes, belly plate and pattern keep same-body species individually readable. */
    ellipse(cx+7,cy-3,2,2,outline); putPixel(cx+7,cy-3,RGB5(31,31,26));
    if (s->variant) {
        if ((s->variant%3)==0) triangle(cx-5,cy+2,cx,cy-5,cx+5,cy+2,light);
        else if ((s->variant%3)==1) { putPixel(cx-8,cy+4,light); putPixel(cx-10,cy+7,light); }
        else line(cx-4,cy+13,cx+4,cy+13,shade);
    }
    if (s->pattern==0) {
        ellipse(cx+1,cy+6,4,3,light);
    } else if (s->pattern==1) {
        putPixel(cx-5,cy+2,light); putPixel(cx+1,cy+6,light); putPixel(cx-2,cy+10,light);
    } else if (s->pattern==2) {
        line(cx-6,cy+1,cx+5,cy+3,light); line(cx-6,cy+6,cx+5,cy+8,light);
    } else {
        putPixel(cx-6,cy+1,shade); putPixel(cx+1,cy+5,light);
        putPixel(cx-2,cy+10,shade); putPixel(cx+4,cy+11,light);
    }
    (void)cX; (void)cY; (void)x;
}
static void battleBackground(void) {
    int x;
    rect(0,0,W,H,RGB5(17,24,29));
    rect(0,48,W,58,RGB5(19,25,17));
    ellipse(174,67,55,19,RGB5(10,20,10));
    ellipse(46,72,45,16,RGB5(10,20,10));
    rect(0,105,W,55,RGB5(9,14,10));
    for (x=0;x<W;x+=7) {
        line(x,109,x-2,103-(x%4),RGB5(17,27,9));
        if(x%3==0) putPixel(x+3,120,RGB5(21,28,11));
    }
}
static void drawBattle(void) {
    const SupremonSpecies *s=speciesAt(wildSpecies);
    battleBackground();
    rect(5,5,230,18,RGB5(3,7,9)); rect(6,6,228,16,RGB5(10,16,17));
    drawText(11,11,"WILD",RGB5(31,31,27));
    drawText(34,11,s->name,RGB5(31,31,27));
    drawText(176,11,"TYPE",RGB5(23,27,25));
    drawText(198,11,(s->element==ELEM_MOSS)?"MOSS":
        (s->element==ELEM_EMBER)?"FIRE":
        (s->element==ELEM_TIDE)?"TIDE":
        (s->element==ELEM_GALE)?"GALE":
        (s->element==ELEM_STONE)?"ROCK":
        (s->element==ELEM_SPARK)?"VOLT":
        (s->element==ELEM_SHADE)?"SHADE":"GEM",typeLight[s->element]);
    drawBattleCreature(wildSpecies,158,70);
    rect(4,112,232,44,RGB5(2,4,6));
    rect(6,114,228,40,RGB5(10,14,14));
    if (battleState==1) {
        drawText(13,121,"CAUGHT AND REGISTERED!",RGB5(31,31,27));
        drawText(13,133,"A TO CONTINUE",RGB5(25,28,25));
    } else if (battleState==2) {
        drawText(13,121,"NO ORBS LEFT!",RGB5(31,23,14));
        drawText(13,133,"B TO RUN",RGB5(25,28,25));
    } else {
        drawText(13,119,"A THROW ORB",RGB5(31,31,27));
        drawText(13,130,"B RUN AWAY",RGB5(25,28,25));
        drawText(157,130,"ORB",RGB5(20,26,24));
        drawText(177,130,"X",RGB5(20,26,24));
        if (orbCount>9) drawText(192,130,"12",RGB5(31,27,12));
        else if (orbCount>0) { putPixel(194,130,RGB5(31,27,12)); drawText(192,130,(orbCount==1)?"1":(orbCount==2)?"2":(orbCount==3)?"3":(orbCount==4)?"4":(orbCount==5)?"5":(orbCount==6)?"6":(orbCount==7)?"7":(orbCount==8)?"8":"9",RGB5(31,27,12)); }
        else drawText(192,130,"0",RGB5(31,10,8));
    }
}
static int inGrass(int id,int x,int y) {
    if (id==MAP_LUMEN_TOWN || id==MAP_HIGHVALE_CITY || id==MAP_PEBBLEBROOK_VILLAGE)
        return 0;
    if (x>=17 && x<=66 && y>=18 && y<=46) return 1;
    if (x>=171 && x<=220 && y>=111 && y<=138) return 1;
    if ((id==MAP_ROUTE1_MEADOWPATH || id==MAP_FERNROOT_VALE ||
         id==MAP_MOONLIT_MARSH || id==MAP_DUSKFEN_TRAIL) &&
        x>=42 && x<=80 && y>=105 && y<=127) return 1;
    return 0;
}
static int blockedPoint(int id,int x,int y) {
    if (x<4 || x>W-5 || y<4 || y>H-5) return 1;
    if (id==MAP_LUMEN_TOWN) {
        if (x>13&&x<70&&y>22&&y<55) return 1;
        if (x>151&&x<208&&y>22&&y<55) return 1;
        if (x>13&&x<70&&y>113&&y<151) return 1;
        if (x>151&&x<208&&y>113&&y<151) return 1;
        if (x>189&&x<216&&y>61&&y<78) return 1;
        if (x>75&&x<94&&y>45&&y<56) return 1;
        if (x>=83&&x<=99&&y>=91&&y<=108) return 1;
        if (x>=135&&x<=151&&y>=91&&y<=108) return 1;
    }
    if (id==MAP_PEBBLEBROOK_VILLAGE) {
        if (x>13&&x<68&&y>25&&y<53) return 1;
        if (x>168&&x<224&&y>24&&y<53) return 1;
    }
    if (id==MAP_HIGHVALE_CITY) {
        if (x>12&&x<66&&y>22&&y<52) return 1;
        if (x>171&&x<224&&y>22&&y<52) return 1;
    }
    if (id!=MAP_LUMEN_TOWN && id!=MAP_HIGHVALE_CITY && id!=MAP_PEBBLEBROOK_VILLAGE) {
        if ((id%3!=0 && x>=7&&x<=16&&y>=13&&y<=27) ||
            (id%4!=1 && x>=204&&x<=214&&y>=15&&y<=29) ||
            (id%3==1 && x>=12&&x<=22&&y>=108&&y<=122) ||
            (id%4==2 && x>=205&&x<=216&&y>=107&&y<=122)) return 1;
    }
    if (id==MAP_CRYSTAL_LAKE && x>132&&x<216&&y>16&&y<60) return 1;
    if (id==MAP_FERNROOT_VALE && x>39&&x<91&&y>17&&y<53) return 1;
    if (id==MAP_MAGMA_CAVES && x>145&&x<210&&y>15&&y<67) return 1;
    if (id==MAP_ROUTE1_MEADOWPATH && x>=166&&x<=182&&y>=90&&y<=107) return 1;
    if (id!=MAP_LUMEN_TOWN && id!=MAP_HIGHVALE_CITY && id!=MAP_PEBBLEBROOK_VILLAGE &&
        id%4==1 && x>=70&&x<=86&&y>=90&&y<=107) return 1;
    return 0;
}
static int blocked(int id,int x,int y) {
    /* Four-corner feet hitbox, wider than a point check. */
    return blockedPoint(id,x-4,y+5) || blockedPoint(id,x+4,y+5) ||
           blockedPoint(id,x-4,y+10) || blockedPoint(id,x+4,y+10);
}
static int transition(int *x,int *y) {
    int next=-1, changed=0;
    if (*x<4 && *y>=60 && *y<=100) {
        next=worldMaps[mapId].west;
        if(next>=0) { mapId=next; *x=W-7; changed=1; }
        else *x=4;
    } else if (*x>W-5 && *y>=60 && *y<=100) {
        next=worldMaps[mapId].east;
        if(next>=0) { mapId=next; *x=6; changed=1; }
        else *x=W-5;
    } else if (*y<4 && *x>=100 && *x<=140) {
        next=worldMaps[mapId].north;
        if(next>=0) { mapId=next; *y=H-8; changed=1; }
        else *y=4;
    } else if (*y>H-5 && *x>=100 && *x<=140) {
        next=worldMaps[mapId].south;
        if(next>=0) { mapId=next; *y=7; changed=1; }
        else *y=H-5;
    }
    if (changed) { randomState += (unsigned int)(mapId*319+*x+*y); grassSteps=0; }
    return changed;
}
static int nearLab(void) {
    return mapId==MAP_LUMEN_TOWN && px>145 && px<209 && py>=55 && py<=72;
}
static void drawStarterScreen(void) {
    int picks[3]={0,16,24};
    rect(0,0,W,H,RGB5(4,8,11));
    rect(7,8,226,144,RGB5(12,19,19));
    drawText(66,16,"CHOOSE A PARTNER",RGB5(31,31,26));
    drawBattleCreature(picks[starterPick],120,67);
    drawText(18,108,"LEFT RIGHT TO CHOOSE",RGB5(24,27,24));
    drawText(20,120,speciesAt(picks[starterPick])->name,RGB5(31,31,27));
    drawText(20,133,"A CONFIRM B BACK",RGB5(24,27,24));
}
static void drawDex(void) {
    rect(0,0,W,H,RGB5(3,6,10));
    rect(5,5,230,150,RGB5(12,18,20));
    drawText(12,11,"SUPREMON CODEX",RGB5(31,31,27));
    drawText(12,21,"OWNED",RGB5(24,27,24));
    if (ownedCount<10) drawText(38,21,(ownedCount==0)?"0":(ownedCount==1)?"1":(ownedCount==2)?"2":(ownedCount==3)?"3":(ownedCount==4)?"4":(ownedCount==5)?"5":(ownedCount==6)?"6":(ownedCount==7)?"7":(ownedCount==8)?"8":"9",RGB5(31,27,13));
    else drawText(38,21,"10+",RGB5(31,27,13));
    drawBattleCreature(dexIndex,121,72);
    drawText(12,111,speciesAt(dexIndex)->name,RGB5(31,31,27));
    drawText(12,122,owned[dexIndex]?"REGISTERED":"NOT REGISTERED",owned[dexIndex]?RGB5(11,29,13):RGB5(25,18,12));
    drawText(12,139,"LEFT RIGHT B BACK",RGB5(24,27,24));
}
static void drawHUD(void) {
    rect(0,0,W,9,RGB5(2,6,5));
    drawTextN(3,2,worldMaps[mapId].name,RGB5(28,30,25),25);
    drawText(194,2,"ORB",RGB5(21,25,22));
    if(orbCount>=10) drawText(214,2,"12",RGB5(31,28,14));
    else if(orbCount==0) drawText(214,2,"0",RGB5(31,11,8));
    else drawText(214,2,(orbCount==1)?"1":(orbCount==2)?"2":(orbCount==3)?"3":(orbCount==4)?"4":(orbCount==5)?"5":(orbCount==6)?"6":(orbCount==7)?"7":(orbCount==8)?"8":"9",RGB5(31,28,14));
}

int main(void) {
    irqInit();
    irqEnable(IRQ_VBLANK);
    SetMode(MODE_3 | BG2_ENABLE);
    while (1) {
        u16 keys, down;
        scanKeys();
        keys=keysHeld(); down=keysDown();

        if (gameMode==MODE_FIELD) {
            int nx=px, ny=py, moved=0;
            if (down & KEY_SELECT) gameMode=MODE_WORLD_MAP;
            else if (down & KEY_START) {
                dexIndex=0;
                while(dexIndex<SUPREMON_SPECIES_COUNT && !owned[dexIndex]) dexIndex++;
                if(dexIndex>=SUPREMON_SPECIES_COUNT) dexIndex=0;
                gameMode=MODE_DEX;
            } else {
                if (keys & KEY_LEFT) nx--;
                if (keys & KEY_RIGHT) nx++;
                if (keys & KEY_UP) ny--;
                if (keys & KEY_DOWN) ny++;
                if (transition(&nx,&ny)) { px=nx; py=ny; moved=1; }
                else {
                    if (!blocked(mapId,nx,py)) { moved = moved || (nx!=px); px=nx; }
                    if (!blocked(mapId,px,ny)) { moved = moved || (ny!=py); py=ny; }
                }
                if (moved) {
                    if (++tick>=7) { tick=0; walkFrame^=1; }
                    if (inGrass(mapId,px,py)) {
                        if (++grassSteps>=17) {
                            grassSteps=0;
                            if ((randomNext()%100)<24) {
                                int slot=(int)(randomNext()%8);
                                if (mapId!=MAP_LUMEN_TOWN && mapId!=MAP_ROUTE1_MEADOWPATH && (randomNext()%100)<42)
                                    wildSpecies=64+(int)(randomNext()%265);
                                else wildSpecies=encounterPools[worldMaps[mapId].habitat][slot];
                                battleState=0; gameMode=MODE_BATTLE;
                            }
                        }
                    } else grassSteps=0;
                }
                if ((down & KEY_A) && gameMode==MODE_FIELD) {
                    if (nearLab() && !starterChosen) gameMode=MODE_STARTER;
                    else if (mapId==MAP_LUMEN_TOWN && px>75 && px<111 && py>81 && py<110) {
                        /* Town notice board: small interaction without a modal dialogue engine. */
                        randomState += 7;
                    }
                }
            }
        } else if (gameMode==MODE_WORLD_MAP) {
            if (down & (KEY_SELECT|KEY_B)) gameMode=MODE_FIELD;
        } else if (gameMode==MODE_STARTER) {
            if (down & KEY_LEFT) starterPick=(starterPick+2)%3;
            if (down & KEY_RIGHT) starterPick=(starterPick+1)%3;
            if (down & KEY_B) gameMode=MODE_FIELD;
            if (down & KEY_A) {
                int picks[3]={0,16,24};
                owned[picks[starterPick]]=1; ownedCount=1; starterChosen=1;
                gameMode=MODE_FIELD;
            }
        } else if (gameMode==MODE_BATTLE) {
            if (down & KEY_B) gameMode=MODE_FIELD;
            else if (down & KEY_A) {
                if (battleState==1 || battleState==2) gameMode=MODE_FIELD;
                else if (orbCount<=0) battleState=2;
                else {
                    orbCount--;
                    if ((randomNext()%100)<61 || orbCount==0) {
                        if (!owned[wildSpecies]) { owned[wildSpecies]=1; ownedCount++; }
                        battleState=1;
                    } else {
                        /* Misses are allowed; the player can try again or escape. */
                    }
                }
            }
        } else if (gameMode==MODE_DEX) {
            if (down & KEY_B || down & KEY_START) gameMode=MODE_FIELD;
            else if (down & KEY_LEFT) dexIndex=(dexIndex+SUPREMON_SPECIES_COUNT-1)%SUPREMON_SPECIES_COUNT;
            else if (down & KEY_RIGHT) dexIndex=(dexIndex+1)%SUPREMON_SPECIES_COUNT;
        }

        if (gameMode==MODE_FIELD) {
            drawWorld(mapId,px,py,walkFrame);
            drawHUD();
            drawText(3,151,"A ACT",RGB5(22,26,22));
            drawText(38,151,"START DEX",RGB5(22,26,22));
            drawText(102,151,"SELECT MAP",RGB5(22,26,22));
        } else if (gameMode==MODE_WORLD_MAP) drawWorldMap();
        else if (gameMode==MODE_STARTER) drawStarterScreen();
        else if (gameMode==MODE_DEX) drawDex();
        else if (gameMode==MODE_BATTLE) drawBattle();

        VBlankIntrWait();
        REG_DMA3SAD=(u32)backBuffer;
        REG_DMA3DAD=(u32)&MODE3_FB[0][0];
        REG_DMA3CNT=DMA_ENABLE|(W*H);
    }
    return 0;
}

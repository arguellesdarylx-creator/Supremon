#include <gba.h>

#define W 240
#define H 160
#define TILE 8

static void rect(int x, int y, int w, int h, u16 c) {
    int yy, xx;
    for (yy = y; yy < y + h; ++yy)
        for (xx = x; xx < x + w; ++xx)
            if (xx >= 0 && xx < W && yy >= 0 && yy < H)
                MODE3_FB[yy][xx] = c;
}
static void putPixel(int x, int y, u16 c) {
    if (x >= 0 && x < W && y >= 0 && y < H) MODE3_FB[y][x] = c;
}
static void line(int x0, int y0, int x1, int y1, u16 c) {
    int dx = x1 > x0 ? x1-x0 : x0-x1, sx = x0 < x1 ? 1 : -1;
    int dy = y1 > y0 ? y0-y1 : y1-y0, sy = y0 < y1 ? 1 : -1;
    int err = dx + dy;
    for (;;) {
        putPixel(x0, y0, c);
        if (x0 == x1 && y0 == y1) break;
        { int e2 = 2 * err;
          if (e2 >= dy) { err += dy; x0 += sx; }
          if (e2 <= dx) { err += dx; y0 += sy; } }
    }
}

/* Original 8x8 grass texture, deliberately authored for Supremon. */
static void grassTile(int tx, int ty, int variant) {
    int x = tx*TILE, y = ty*TILE, i;
    u16 base = variant ? RGB5(11,23,8) : RGB5(12,25,9);
    rect(x, y, TILE, TILE, base);
    for (i = 0; i < 4; ++i) {
        putPixel(x + ((tx*3 + ty*5 + i*3) & 7),
           y + ((tx*7 + ty*2 + i*5) & 7),
           (i & 1) ? RGB5(16,28,10) : RGB5(7,20,6));
    }
}
static void ground(void) {
    int tx, ty;
    for (ty = 0; ty < H/TILE; ++ty)
        for (tx = 0; tx < W/TILE; ++tx)
            grassTile(tx, ty, (tx + ty) & 1);
    /* flower patches */
    for (tx = 10; tx < 29; tx += 5) {
        putPixel(tx*TILE+2, 13*TILE+2, RGB5(31,12,20));
        putPixel(tx*TILE+3, 13*TILE+3, RGB5(31,28,13));
        putPixel(tx*TILE+5, 14*TILE+5, RGB5(31,28,13));
    }
}
static void path(int x, int y, int w, int h) {
    rect(x, y, w, h, RGB5(22,18,11));
    /* warm dirt flecks */
    { int i; for (i=0; i<w; i+=13) {
        putPixel(x+i+3, y+4+(i%7), RGB5(26,22,14));
        if (h > 10) putPixel(x+i+8, y+h-5-(i%5), RGB5(17,14,9));
    } }
}
static void tree(int x, int y) {
    /* shadow, trunk, layered original canopy */
    rect(x+5, y+17, 10, 12, RGB5(6,13,5));
    rect(x+8, y+15, 5, 14, RGB5(17,10,4));
    rect(x+3, y+7, 15, 14, RGB5(2,15,6));
    rect(x, y+4, 17, 13, RGB5(3,20,7));
    rect(x+4, y, 12, 13, RGB5(5,25,9));
    rect(x+6, y+3, 4, 5, RGB5(10,29,12));
    putPixel(x+13,y+8,RGB5(8,28,10)); putPixel(x+2,y+11,RGB5(8,26,9));
}
static void building(int x, int y, int w, int wallH, int roofType) {
    int i;
    /* foundation and timber frame */
    rect(x+2, y+wallH+4, w-4, 4, RGB5(7,12,7));
    rect(x, y+10, w, wallH, RGB5(25,22,15));
    rect(x+3, y+13, w-6, wallH-4, RGB5(29,26,19));
    /* roof with eaves and alternating shingle bands */
    rect(x-3, y+6, w+6, 8, RGB5(12,5,7));
    rect(x, y+2, w, 10, roofType ? RGB5(17,7,8) : RGB5(20,8,7));
    for (i=4; i<w-3; i+=7) {
        line(x+i, y+3, x+i-2, y+10, roofType ? RGB5(24,10,10) : RGB5(26,12,9));
        putPixel(x+i+1, y+6, RGB5(9,4,6));
    }
    /* doorway, threshold, windows */
    rect(x+w/2-4, y+wallH-1, 8, 13, RGB5(12,7,5));
    rect(x+w/2-2, y+wallH+2, 4, 8, RGB5(18,11,6));
    rect(x+6, y+17, 8, 7, RGB5(5,17,24));
    rect(x+7, y+18, 6, 5, RGB5(13,25,29));
    rect(x+w-14, y+17, 8, 7, RGB5(5,17,24));
    rect(x+w-13, y+18, 6, 5, RGB5(13,25,29));
    line(x+6,y+20,x+13,y+20,RGB5(23,23,17));
    line(x+w-14,y+20,x+w-7,y+20,RGB5(23,23,17));
}
static void sign(int x, int y, u16 trim) {
    rect(x+6,y+8,3,9,RGB5(17,10,4));
    rect(x,y,15,9,RGB5(18,11,5));
    rect(x+1,y+1,13,6,trim);
    rect(x+3,y+3,9,1,RGB5(29,25,17));
}
static void pond(int x, int y) {
    rect(x+3,y,23,3,RGB5(6,14,5));
    rect(x,y+3,29,14,RGB5(5,15,23));
    rect(x+3,y+5,22,9,RGB5(6,20,29));
    rect(x+7,y+6,8,2,RGB5(15,27,31));
    rect(x+18,y+11,6,1,RGB5(12,25,30));
    rect(x+1,y+17,27,3,RGB5(6,14,5));
    rect(x+5,y+2,5,2,RGB5(6,14,5));
}
static void player(int x, int y, int step) {
    /* Original Supremon trainer: red cap, dark hair, red jacket, backpack and blue trousers.
       A classic monster-catching hero silhouette, drawn from scratch rather than copied sprite art. */
    rect(x-6,y+12,12,3,RGB5(5,11,5)); /* ground shadow */

    /* Head, ears and dark hair */
    rect(x-4,y-5,8,7,RGB5(25,18,12));
    rect(x-5,y-4,2,4,RGB5(25,18,12));
    rect(x+3,y-4,2,4,RGB5(25,18,12));
    rect(x-4,y-6,8,3,RGB5(3,4,7));
    putPixel(x-3,y-2,RGB5(2,3,4));
    putPixel(x+2,y-2,RGB5(2,3,4));

    /* Signature red cap with pale front panel and dark brim */
    rect(x-6,y-9,12,4,RGB5(24,5,6));
    rect(x-4,y-10,8,2,RGB5(24,5,6));
    rect(x-2,y-8,4,2,RGB5(27,27,23));
    rect(x-7,y-6,14,2,RGB5(12,4,5));

    /* Red jacket, dark collar and light shirt detail */
    rect(x-5,y-4,10,3,RGB5(20,5,6));
    rect(x-6,y-1,12,7,RGB5(23,6,7));
    rect(x-2,y-1,4,6,RGB5(27,25,20));
    line(x,y,x,y+4,RGB5(8,8,10));
    putPixel(x-4,y+1,RGB5(28,12,10));
    putPixel(x+4,y+1,RGB5(28,12,10));

    /* Backpack straps and small golden pack peeking over shoulders */
    rect(x-7,y-1,2,6,RGB5(23,15,5));
    rect(x+5,y-1,2,6,RGB5(23,15,5));
    rect(x-7,y+1,2,4,RGB5(19,11,4));

    /* Blue trousers and separate dark shoes, animated stride */
    rect(x-4,y+6,8,4,RGB5(5,10,25));
    rect(x-4,y+9,3,4,RGB5(5,10,25));
    rect(x+1,y+9,3,4,RGB5(5,10,25));
    if (step) {
        rect(x-5,y+12,4,2,RGB5(3,3,5));
        rect(x+2,y+12,4,2,RGB5(3,3,5));
        putPixel(x-4,y+11,RGB5(25,18,12));
    } else {
        rect(x-4,y+12,4,2,RGB5(3,3,5));
        rect(x+1,y+12,4,2,RGB5(3,3,5));
        putPixel(x+3,y+11,RGB5(25,18,12));
    }
}
static void npc(int x, int y, int coat) {
    rect(x-4,y+10,9,2,RGB5(6,13,7));
    rect(x-3,y-4,6,6,RGB5(25,18,12));
    rect(x-4,y-6,8,3,RGB5(20,14,7));
    putPixel(x-1,y-1,RGB5(2,3,4)); putPixel(x+2,y-1,RGB5(2,3,4));
    rect(x-4,y+2,8,6,coat);
    rect(x-5,y+3,2,5,RGB5(25,18,12));
    rect(x+4,y+3,2,5,RGB5(25,18,12));
    rect(x-3,y+8,2,3,RGB5(4,5,8)); rect(x+1,y+8,2,3,RGB5(4,5,8));
}
static int blocked(int x, int y) {
    /* Building footprints, trees and pond are solid. */
    if (x < 5 || x > W-5 || y < 10 || y > H-5) return 1;
    if (y < 56 && ((x > 12 && x < 68) || (x > 78 && x < 134) ||
                   (x > 144 && x < 202))) return 1;
    if (y > 48 && y < 88 && x > 20 && x < 54) return 1;
    if (x > 178 && x < 211 && y > 79 && y < 105) return 1;
    if ((x > 6 && x < 25 && y < 44) || (x > 212 && y < 44) ||
        (x < 27 && y > 111) || (x > 213 && y > 111)) return 1;
    return 0;
}
static void drawTown(int px, int py, int frame) {
    ground();
    /* Main avenue and branch paths connect each doorway to the plaza. */
    path(0, 105, W, 18);
    path(108, 45, 18, 76);
    path(30, 40, 18, 72);
    path(30, 73, 178, 13);
    /* small plaza and garden borders */
    rect(70,73,38,20,RGB5(10,21,8));
    rect(72,75,34,16,RGB5(14,25,10));
    rect(76,78,26,10,RGB5(17,27,12));
    /* Town buildings: home, research lab, healing house, supply shop. */
    building(17,14,48,25,0);
    building(82,14,48,25,1);
    building(17,55,48,25,1);
    building(145,55,48,25,0);
    /* Colored original roof crests identify services visually. */
    rect(35,16,12,3,RGB5(25,20,13));
    rect(99,16,13,3,RGB5(8,23,30));
    rect(34,57,13,3,RGB5(24,24,26));
    rect(162,57,13,3,RGB5(27,20,8));
    /* fences, hedges, trees, pond, sign and flowers */
    rect(70,35,4,21,RGB5(5,17,7)); rect(74,35,4,21,RGB5(5,17,7));
    tree(4,46); tree(207,17); tree(216,49);
    tree(4,123); tree(218,125); tree(62,126); tree(150,128);
    pond(183,89);
    sign(83,91,RGB5(24,19,9));
    sign(53,95,RGB5(10,22,27));
    /* garden stepping stones and flower clusters */
    rect(24,89,3,3,RGB5(25,23,17)); rect(32,89,3,3,RGB5(25,23,17));
    putPixel(13,91,RGB5(31,10,20)); putPixel(15,94,RGB5(31,27,10));
    putPixel(68,111,RGB5(31,10,20)); putPixel(71,114,RGB5(31,27,10));
    putPixel(136,91,RGB5(31,10,20)); putPixel(139,94,RGB5(31,27,10));
    putPixel(200,112,RGB5(31,10,20)); putPixel(203,115,RGB5(31,27,10));
    /* two townsfolk wandering the square */
    npc(91,111,RGB5(25,10,15));
    npc(160,99,RGB5(8,20,12));
    player(px,py,frame);
}
int main(void) {
    int px = 120, py = 139, frame = 0, tick = 0;
    irqInit();
    irqEnable(IRQ_VBLANK);
    SetMode(MODE_3 | BG2_ENABLE);
    while (1) {
        int nx = px, ny = py;
        scanKeys();
        {
            u16 keys = keysHeld();
            if (keys & KEY_LEFT)  nx--;
            if (keys & KEY_RIGHT) nx++;
            if (keys & KEY_UP)    ny--;
            if (keys & KEY_DOWN)  ny++;
        }
        if (!blocked(nx, ny)) { px = nx; py = ny; }
        if (++tick >= 8) { tick = 0; frame ^= 1; }
        drawTown(px, py, frame);
        VBlankIntrWait();
    }
    return 0;
}

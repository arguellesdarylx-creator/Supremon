#include <gba.h>
#include <stdio.h>

#define SCREEN_W 240
#define SCREEN_H 160

static void fillRect(int x, int y, int w, int h, u16 color) {
    for (int yy = y; yy < y + h; yy++) {
        for (int xx = x; xx < x + w; xx++) {
            if (xx >= 0 && xx < SCREEN_W && yy >= 0 && yy < SCREEN_H)
                ((u16*)MODE3_VRAM)[yy * SCREEN_W + xx] = color;
        }
    }
}
static void line(int x0, int y0, int x1, int y1, u16 color) {
    int dx = x1 > x0 ? x1-x0 : x0-x1, sx = x0 < x1 ? 1 : -1;
    int dy = y1 > y0 ? y0-y1 : y1-y0, sy = y0 < y1 ? 1 : -1;
    int err = dx + dy;
    for (;;) {
        if (x0 >= 0 && x0 < SCREEN_W && y0 >= 0 && y0 < SCREEN_H)
            ((u16*)MODE3_VRAM)[y0 * SCREEN_W + x0] = color;
        if (x0 == x1 && y0 == y1) break;
        int e2 = 2 * err;
        if (e2 >= dy) { err += dy; x0 += sx; }
        if (e2 <= dx) { err += dx; y0 += sy; }
    }
}
static void tree(int x, int y) {
    fillRect(x+5,y+14,6,14,RGB5(16,9,4));
    fillRect(x,y+3,16,15,RGB5(3,19,7));
    fillRect(x+3,y,10,15,RGB5(5,25,8));
    fillRect(x+5,y+3,3,4,RGB5(12,31,12));
}
static void house(int x, int y) {
    fillRect(x,y+13,44,27,RGB5(25,22,15));
    fillRect(x+5,y+18,9,10,RGB5(10,22,29));
    fillRect(x+30,y+18,9,10,RGB5(10,22,29));
    fillRect(x+18,y+25,9,15,RGB5(12,8,6));
    line(x-3,y+14,x+21,y,RGB5(18,5,5));
    line(x+21,y,x+47,y+14,RGB5(18,5,5));
    line(x-3,y+14,x+47,y+14,RGB5(18,5,5));
}
static void drawPlayer(int x, int y) {
    fillRect(x-4,y-7,8,8,RGB5(31,21,14));
    fillRect(x-5,y+1,10,9,RGB5(7,12,29));
    fillRect(x-5,y+10,4,5,RGB5(8,8,9));
    fillRect(x+1,y+10,4,5,RGB5(8,8,9));
    fillRect(x-6,y-8,12,3,RGB5(3,3,5));
    fillRect(x-4,y-11,8,4,RGB5(3,3,5));
}
static void drawScene(int px, int py) {
    fillRect(0, 0, SCREEN_W, SCREEN_H, RGB5(9,24,10));
    // Meadow and winding path
    fillRect(0,65,240,95,RGB5(12,26,10));
    fillRect(0,102,240,31,RGB5(22,18,11));
    fillRect(0,108,240,2,RGB5(25,21,14));
    fillRect(0,128,240,2,RGB5(17,14,9));
    // town square
    fillRect(73,68,94,35,RGB5(17,25,13));
    house(94,18);
    tree(18,18); tree(42,42); tree(195,17); tree(213,48);
    tree(15,115); tree(218,117);
    // signpost
    fillRect(53,79,3,15,RGB5(16,9,4));
    fillRect(45,76,20,9,RGB5(23,15,5));
    fillRect(47,78,16,5,RGB5(29,22,10));
    // little pond
    fillRect(173,78,27,17,RGB5(7,17,27));
    fillRect(177,81,18,2,RGB5(13,25,31));
    // flowers
    fillRect(28,91,2,2,RGB5(31,8,18)); fillRect(34,95,2,2,RGB5(31,27,8));
    fillRect(204,97,2,2,RGB5(31,8,18)); fillRect(187,57,2,2,RGB5(31,27,8));
    drawPlayer(px, py);
}
int main(void) {
    int px = 120, py = 119;
    irqInit();
    irqEnable(IRQ_VBLANK);
    SetMode(MODE_3 | BG2_ENABLE);
    while (1) {
        scanKeys();
        u16 keys = keysHeld();
        if (keys & KEY_LEFT  && px > 7)   px -= 1;
        if (keys & KEY_RIGHT && px < 233) px += 1;
        if (keys & KEY_UP    && py > 14)  py -= 1;
        if (keys & KEY_DOWN  && py < 151) py += 1;
        drawScene(px, py);
        VBlankIntrWait();
    }
    return 0;
}

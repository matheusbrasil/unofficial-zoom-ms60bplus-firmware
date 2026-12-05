/* MS-60B+ 1.20, phase 8E: MENU > LIGHT COLOR = fixed backlight colour.
   0 = AUTO (was DYNAMIC in 8E; stock: colour follows the effect type, white in menus); 1..10 = one fixed colour everywhere,
   except the tuner, which keeps calling the colour setter c022e780 directly (green in tune, white otherwise).
   The setting lives in global settings field 18 (RAM 11F03F88, 7 bits, dormant in 1.20, saved with the global
   record by the firmware's own changed-settings check c01fc830 / c01fc428). The palette and its NORMAL/BRIGHT
   brightness are the firmware's own (MENU > BACKLIGHT). Externs are absolute firmware addresses (link.cmd). */
extern void fw_led(int zero, unsigned idx);                                            /* c022e780 */
extern int  fw_value_key(void *ev, int (*get)(void), void (*set)(int), int min, int max); /* c021fd74 */
extern void fw_value_draw(int layer, const char *title, const char *value, int font, int hint); /* c021fe54 */
extern void fw_enter_value(void);                                                      /* c021fe44 */
extern const unsigned char lab_col[], pic_col[];

#define F18  (*(volatile unsigned *)0x11F03F88u)
#define NCOL 10

/* list position -> firmware palette index; position 0 (AUTO) previews the menu white */
static const unsigned char pal[NCOL + 1] = { 8, 8, 3, 2, 5, 7, 4, 14, 6, 15, 1 };
static const char *const names[NCOL + 1] = {
    "AUTO", "WHITE", "RED", "ORANGE", "YELLOW", "GREEN", "CYAN", "TEAL", "BLUE", "VIOLET", "PINK" };
static const char title[] = "LIGHT COLOR";

static int get_col(void) { unsigned v = F18; return v <= NCOL ? (int)v : 0; }

/* every non-tuner colour change goes through here (the 7 CALLP sites are retargeted by build.py) */
void led_color(int zero, unsigned idx)
{
    unsigned v = F18;
    if (idx != 0 && v != 0 && v <= NCOL) idx = pal[v];   /* off (0) always passes */
    fw_led(zero, idx);
}

static void set_col(int v) { F18 = (unsigned)v; fw_led(0, pal[v]); }   /* live preview */

int  key_col(void *ev) { return fw_value_key(ev, get_col, set_col, 0, NCOL); }
void draw_col(int layer) { fw_value_draw(layer, title, names[get_col()], 0, 1); }

typedef struct { unsigned id; const void *label, *alt, *pic; void *enter, *exit, *draw, *x1c, *key; } desc_t;
#pragma DATA_SECTION(desc_col, ".leddesc")
const desc_t desc_col = { 15, lab_col, 0, pic_col, (void *)fw_enter_value, 0, (void *)draw_col, 0, (void *)key_col };

/* MENU list, 23 ids: the phase-7 list with LIGHT COLOR (15) right after BACKLIGHT (4) */
#pragma DATA_SECTION(menu_list, ".ledlist")
const unsigned menu_list[23] = { 25, 14, 9, 30, 17, 10, 18, 19, 24, 6, 22, 28, 29, 23, 4, 15, 5, 16, 2, 3, 12, 7, 27 };

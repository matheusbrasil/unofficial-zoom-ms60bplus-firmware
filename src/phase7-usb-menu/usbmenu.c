/* MS-60B+ 1.20: MENU items "USB MONITOR" (id 2) and "USB REC GAIN" (id 3), built on the firmware's own
   single-value setting screen (the code behind OUTPUT VOLUME / USB MIDI CH / CONTRAST, identical to the
   MS-80IR+ 1.10 USB REC GAIN item). Every extern below is an absolute firmware address (link.cmd). */
extern int  fw_value_key(void *ev, int (*get)(void), void (*set)(int), int min, int max); /* c021fd74 */
extern void fw_value_draw(int layer, const char *title, const char *value, int font, int hint); /* c021fe54 */
extern int  fw_snprintf(char *buf, unsigned n, const char *fmt, ...);   /* c0236a00 */
extern int  fw_get_monitor(void);      /* c01fc2c4: RAM 11F03FC8 (MONITOR BALANCE, 0-100) */
extern void fw_store_monitor(int v);   /* c01fc004 */
extern void fw_apply_monitor(void);    /* c0228a00: recompute monitor gains */
extern int  fw_get_recgain(void);      /* c01fc2ac: settings field 8 at 11F03F60 (0-30) */
extern void fw_store_recgain(int v);   /* c01fbfec */
extern void fw_apply_recgain(void);    /* c02289d0: recompute record gain (value-15 dB) */
extern const char fw_fmt_d[];          /* c0274e2c "%d" (OUTPUT VOLUME's format) */
extern const unsigned char lab_mon[], pic_mon[], lab_rec[], pic_rec[];
extern const char str_fmt_db[], str_mon[], str_rec[];
extern void fw_enter_value(void);      /* c021fe44: value-screen enter */

static void set_mon(int v) { fw_store_monitor(v); fw_apply_monitor(); }
static void set_rec(int v) { fw_store_recgain(v); fw_apply_recgain(); }

static void draw_val(int layer, const char *title, const char *fmt, int v)
{
    char b[8];
    fw_snprintf(b, 8, fmt, v);
    fw_value_draw(layer, title, b, 0, 1);
}
int  key_mon(void *ev) { return fw_value_key(ev, fw_get_monitor, set_mon, 0, 100); }
int  key_rec(void *ev) { return fw_value_key(ev, fw_get_recgain, set_rec, 0, 30); }
void draw_mon(int layer) { draw_val(layer, str_mon, fw_fmt_d, fw_get_monitor()); }
void draw_rec(int layer) { draw_val(layer, str_rec, str_fmt_db, fw_get_recgain() - 15); }

typedef struct { unsigned id; const void *label, *alt, *pic; void *enter, *exit, *draw, *x1c, *key; } desc_t;
#pragma DATA_SECTION(desc_mon, ".usbdesc")
#pragma DATA_SECTION(desc_rec, ".usbdesc")
const desc_t desc_mon = { 2, lab_mon, 0, pic_mon, (void *)fw_enter_value, 0, (void *)draw_mon, 0, (void *)key_mon };
const desc_t desc_rec = { 3, lab_rec, 0, pic_rec, (void *)fw_enter_value, 0, (void *)draw_rec, 0, (void *)key_rec };

/* MENU list, 22 ids: the stock 20 (HELP 27 kept last) with USB MONITOR (2) and USB REC GAIN (3) after ECO (16),
   the same place the MS-80IR+ puts them. */
#pragma DATA_SECTION(menu_list, ".usblist")
const unsigned menu_list[22] = { 25, 14, 9, 30, 17, 10, 18, 19, 24, 6, 22, 28, 29, 23, 4, 5, 16, 2, 3, 12, 7, 27 };

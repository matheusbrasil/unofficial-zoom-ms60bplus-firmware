"""Phase 8E2 (8E with value 0 named AUTO instead of DYNAMIC, which overflowed the value line): main_ledcolor8e2.bin = phase-8D image (build/irpatch8d/main_irpatch8d.bin) + MENU > LIGHT COLOR
(fixed backlight colour; the tuner keeps its own green/white).
Run from work/:  python -I build/ledcolor8e2/build.py
Needs build/ledcolor8e2/ledcolor.out (cl6x/lnk6x, see notes/backlight_color.md). Every patch checks the
old bytes first; the new code goes only into regions that still hold the stock bytes."""
import struct, sys, hashlib
sys.path.insert(0, 'build/usbmenu2'); sys.path.insert(0, 'build/irpatch8d')
from cinit_rle import sections, mkoff, records, ram

SRC = 'build/irpatch8d/main_irpatch8d.bin'
STOCK = 'main_img.bin'
DST = 'build/ledcolor8e2/main_ledcolor8e2.bin'
ELF = 'build/ledcolor8e2/ledcolor.out'
SRC_SHA = '8a707d67'          # phase-8D MAIN (notes/ir_firmware_patch.md)
FW_LED = 0xc022e780

d = bytearray(open(SRC, 'rb').read())
assert hashlib.sha256(d).hexdigest().startswith(SRC_SHA), 'base is not the 8D image'
st = open(STOCK, 'rb').read()
off = mkoff(sections(d)); offs = mkoff(sections(bytearray(st)))
log = []


def elf_syms_and_loads(path):
    e = open(path, 'rb').read()
    shoff, = struct.unpack_from('<I', e, 0x20); shentsize, shnum, shstrndx = struct.unpack_from('<HHH', e, 0x2e)
    sh = [struct.unpack_from('<IIIIIIIIII', e, shoff + i * shentsize) for i in range(shnum)]
    strtab = sh[shstrndx]
    def nm(tab, o): s = e[tab[4] + o:]; return s[:s.index(b'\0')].decode()
    loads = []; syms = {}
    for s in sh:
        if s[1] == 1 and (s[2] & 2) and s[5]:
            loads.append((nm(strtab, s[0]), s[3], e[s[4]:s[4] + s[5]]))
        if s[1] == 2:
            stt = sh[s[6]]
            for i in range(s[5] // 16):
                n, v, sz, info, oth, shn = struct.unpack_from('<IIIBBH', e, s[4] + 16 * i)
                if n: syms[nm(stt, n)] = v
    return loads, syms


def put(addr, new, what):
    o = off(addr); assert o is not None, hex(addr)
    assert off(addr + len(new) - 1) == o + len(new) - 1, 'crosses a section end at %x' % addr
    log.append('%08x (file %06x) %d bytes %s' % (addr, o, len(new), what))
    d[o:o + len(new)] = new


def word(addr): return struct.unpack_from('<I', d, off(addr))[0]


def callp_target(addr, w):
    c = (w >> 7) & 0x1fffff
    if c & 0x100000: c -= 0x200000
    return (addr & ~0x1f) + 4 * c


def retarget_callp(addr, old_target, new_target):
    w = word(addr)
    assert (w >> 2) & 0x1f == 0x04 and (w >> 1) & 1 == 1, 'not CALLP.S2 at %08x: %08x' % (addr, w)
    assert callp_target(addr, w) == old_target, '%08x calls %08x' % (addr, callp_target(addr, w))
    c = (new_target - (addr & ~0x1f)) >> 2
    assert -0x100000 <= c < 0x100000
    nw = (w & ~(0x1fffff << 7)) | ((c & 0x1fffff) << 7)
    assert callp_target(addr, nw) == new_target
    put(addr, struct.pack('<I', nw), 'CALLP %08x -> %08x (%08x -> %08x)' % (old_target, new_target, w, nw))


def mvk_const(addr, old16, new16, high):
    """MVK.S / MVKH.S: 16-bit constant in bits 22..7; opcode field bits 6..2 = 01010 (MVK) / 11010 (MVKH)."""
    w = word(addr)
    assert (w >> 2) & 0x1f == (0x1a if high else 0x0a), 'not %s at %08x: %08x' % ('MVKH' if high else 'MVK', addr, w)
    assert (w >> 7) & 0xffff == old16, '%08x holds %04x, expected %04x' % (addr, (w >> 7) & 0xffff, old16)
    nw = (w & ~(0xffff << 7)) | (new16 << 7)
    put(addr, struct.pack('<I', nw), '%s 0x%04x -> 0x%04x' % ('MVKH' if high else 'MVK', old16, new16))


def repoint(lo_addr, hi_addr, old, new):
    mvk_const(lo_addr, old & 0xffff, new & 0xffff, False)
    mvk_const(hi_addr, old >> 16, new >> 16, True)


loads, syms = elf_syms_and_loads(ELF)
# 1. new code and data, only into the dead regions R10/R11 (link.cmd), which must still hold the stock bytes
REGIONS = [(0xc01dc4a0, 0xc01dc680), (0xc01dc720, 0xc01dcd80)]
for name, addr, data in loads:
    assert any(lo <= addr and addr + len(data) <= hi for lo, hi in REGIONS), (name, hex(addr), len(data))
    o, so = off(addr), offs(addr)
    assert d[o:o + len(data)] == st[so:so + len(data)], '%s region was changed by an earlier phase' % name
    put(addr, data, 'new ' + name)

# 2. every non-tuner backlight colour change goes through led_color (the tuner's c0207614/c0207620 and the
#    blank call c022e8c0 stay on c022e780)
for site in (0xc01f2440, 0xc01f2480, 0xc01f26e0, 0xc0221278, 0xc0221d3c, 0xc0226740, 0xc0226754):
    retarget_callp(site, FW_LED, syms['led_color'])
for site in (0xc0207614, 0xc0207620, 0xc022e8c0):   # unchanged, but must still call c022e780
    assert callp_target(site, word(site)) == FW_LED

# 3. menu item id 15: switch table c0294F68[15] (was the shared "no item" case c0203128)
t15 = 0xc0294F68 + 4 * 15
assert word(t15) == 0xc0203128 and word(0xc0294F68 + 4 * 13) == 0xc0203128
put(t15, struct.pack('<I', syms['case15']), 'item switch case 15 -> %08x' % syms['case15'])

# 4. MENU list: 22 ids at c0203828 (phase 7) -> 23 ids at menu_list; length literal 0x16 -> 0x17
L = syms['menu_list']
repoint(0xc0208054, 0xc0208058, 0xc0203828, L)          # drawer c0208028
repoint(0xc02084c4, 0xc02084c8, 0xc0203828, L)          # open entry c02084c0
repoint(0xc02085b4, 0xc02085b8, 0xc020382c, L + 4)      # model filter c0208590 (not run on the MS-60B+)
recs = records(bytes(d)); R, b, src = ram(recs, 0xc0296664, 4)
assert b == b'\x16\0\0\0' and src[0] == 0xd0f15, (b, src)
d[0xd0f15] = 0x17
log.append('c0296664 (cinit literal, file 0d0f15) 0x16 -> 0x17 menu list length 22 -> 23')
R2, b2, _ = ram(records(bytes(d)), 0xc0296664, 4)
assert b2 == b'\x17\0\0\0'

open(DST, 'wb').write(d)
base = open(SRC, 'rb').read()
diff = sum(1 for a, c in zip(base, d) if a != c)
delta = sum(d) - sum(base)
print('\n'.join(log))
print('symbols:', {k: hex(v) for k, v in syms.items() if k in ('led_color', 'case15', 'menu_list', 'desc_col',
                                                                'key_col', 'draw_col', 'lab_col', 'pic_col')})
print('%s: %d bytes, %d bytes differ from 8D, MAIN byte-sum delta %+d, sha256 %s'
      % (DST, len(d), diff, delta, hashlib.sha256(d).hexdigest()))

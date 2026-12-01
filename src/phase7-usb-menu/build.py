"""Build main_usbmenu2.bin = phase-5 image (build/usbaudio/main_usb.bin) + USB MONITOR / USB REC GAIN menu items.
Run from work/:  python -I build/usbmenu2/build.py
Needs build/usbmenu2/usbmenu.out (cl6x/lnk6x, see notes/usb_menu_port.md). Every patch checks the old bytes first."""
import struct, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cinit_rle import sections, mkoff, records, ram

SRC = 'build/usbaudio/main_usb.bin'
DST = 'build/usbmenu2/main_usbmenu2.bin'
ELF = 'build/usbmenu2/usbmenu.out'

d = bytearray(open(SRC, 'rb').read())
SECS = sections(d); off = mkoff(SECS)
log = []

def elf_syms_and_loads(path):
    e = open(path, 'rb').read()
    shoff, = struct.unpack_from('<I', e, 0x20); shentsize, shnum, shstrndx = struct.unpack_from('<HHH', e, 0x2e)
    sh = [struct.unpack_from('<IIIIIIIIII', e, shoff + i * shentsize) for i in range(shnum)]
    strtab = sh[shstrndx]
    def nm(tab, o): s = e[tab[4] + o:]; return s[:s.index(b'\0')].decode()
    loads = []; syms = {}
    for s in sh:
        name = nm(strtab, s[0])
        if s[1] == 1 and (s[2] & 2) and s[5]:       # PROGBITS + ALLOC
            loads.append((name, s[3], e[s[4]:s[4] + s[5]]))
        if s[1] == 2:                               # SYMTAB
            st = sh[s[6]]
            for i in range(s[5] // 16):
                n, v, sz, info, oth, shn = struct.unpack_from('<IIIBBH', e, s[4] + 16 * i)
                if n: syms[nm(st, n)] = v
    return loads, syms

def put(addr, new, old=None, what=''):
    o = off(addr); assert o is not None, hex(addr)
    assert off(addr + len(new) - 1) == o + len(new) - 1, 'crosses a section end at %x' % addr
    if old is not None:
        assert bytes(d[o:o + len(old)]) == old, '%08x: expected %s found %s' % (addr, old.hex(), d[o:o + len(old)].hex())
    log.append('%08x (file %06x) %d bytes %s: %s -> %s' % (addr, o, len(new), what, d[o:o + len(new)].hex() if len(new) <= 8 else '...', new.hex() if len(new) <= 8 else '(%d bytes)' % len(new)))
    d[o:o + len(new)] = new

def w32(a): return struct.unpack_from('<I', d, off(a))[0]

def set_cst16(addr, cst, expect_old, unit_check):
    """re-encode the 16-bit constant of a 32-bit MVK/MVKH .S instruction (bits 22..7)"""
    w = w32(addr)
    assert (w >> 2) & 0x1f in unit_check, 'not MVK/MVKH at %08x: %08x' % (addr, w)
    assert (w >> 7) & 0xffff == expect_old, '%08x old const %04x' % (addr, (w >> 7) & 0xffff)
    nw = (w & ~(0xffff << 7)) | ((cst & 0xffff) << 7)
    put(addr, struct.pack('<I', nw), struct.pack('<I', w), 'cst16 %04x->%04x' % (expect_old, cst & 0xffff))

MVK, MVKH = {0x0a}, {0x1a}
def repoint(lo_addr, hi_addr, old, new):
    set_cst16(lo_addr, new & 0xffff, old & 0xffff, MVK)
    set_cst16(hi_addr, new >> 16, old >> 16, MVKH)

loads, syms = elf_syms_and_loads(ELF)
REGIONS = {'.text': (0xc022e620, 0xc022e740), '.usbdesc': (0xc02037e0, 0xc02038c0), '.usblist': (0xc02037e0, 0xc02038c0),
           '.usbstr': (0xc02037e0, 0xc02038c0), '.usbbmp': (0xc025d250, 0xc025da60)}
for name, addr, data in loads:
    lo, hi = REGIONS[name]
    assert lo <= addr and addr + len(data) <= hi, (name, hex(addr), len(data))
    put(addr, data, None, 'new ' + name)

# 1. item routines return the new descriptors (ids 2 and 3 are not in the stock list, routines c0239840 / c022e750)
repoint(0xc0239844, 0xc0239848, 0xc028b798, syms['desc_mon'])
repoint(0xc022e754, 0xc022e758, 0xc028b7bc, syms['desc_rec'])
# 2. the three references to the MENU list 0xC028AF78 -> new 22-entry list
repoint(0xc0208054, 0xc0208058, 0xc028af78, syms['menu_list'])        # carousel drawer c0208028
repoint(0xc02084c4, 0xc02084c8, 0xc028af78, syms['menu_list'])        # open selected entry c02084c0
repoint(0xc02085b4, 0xc02085b8, 0xc028af7c, syms['menu_list'] + 4)    # model filter c0208590 (not run on MS-60B+)
# 3. back/confirm in c0203288: ids 2..6 (was 4..6) return to the MENU list like OUTPUT VOLUME
put(0xc0203292, struct.pack('<H', 0xcc00), struct.pack('<H', 0x8c00), 'ADD.L1 A0,-4,A0 -> ADD.L1 A0,-2,A0')
put(0xc0203294, struct.pack('<I', 0x00808bd8), struct.pack('<I', 0x00804bd8), 'CMPLTU.L1 2,A0,A1 -> CMPLTU.L1 4,A0,A1')
# 4. .cinit: MENU list length B14[145] = 0xC0296664, initial value 20 -> 22 (literal byte in the RLE24 stream)
R, b, s = ram(records(bytes(d)), 0xc0296664, 4)
assert b == bytes([20, 0, 0, 0]) and s[0] is not None and R['delim'] != 22, (b, s, R['delim'])
o = s[0]; assert d[o] == 20
log.append('cinit byte file %06x (RAM c0296664, record %08x, delim %02x): 14 -> 16' % (o, R['load'], R['delim']))
d[o] = 22
R2, b2, _ = ram(records(bytes(d)), 0xc0296664, 4)
assert b2 == bytes([22, 0, 0, 0]) and R2['data'][:0x15c] == R['data'][:0x15c] and R2['data'][0x160:] == R['data'][0x160:]

open(DST, 'wb').write(d)
print('\n'.join(log)); print('symbols:', {k: hex(v) for k, v in syms.items() if not k.startswith('fw_') and not k.startswith('__')})
print('wrote', DST)

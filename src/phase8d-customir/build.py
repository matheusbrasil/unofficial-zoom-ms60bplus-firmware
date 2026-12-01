"""Phase 8d: main_irpatch.bin = phase-7 image (build/usbmenu2/main_usbmenu2.bin: USB audio + USB MONITOR / REC GAIN)
+ CUSTOMIR support: .ZIR loading for CUSTOMIR (SFX group), neutral amp cabinet while a CUSTOMIR is in the chain,
one CUSTOMIR per chain; the unused on-pedal WAV import driver becomes an error stub (its body holds the new code).
Run from work/:  python -I build/irpatch8d/build.py
Needs build/irpatch8d/irpatch.out (cl6x/lnk6x, see notes/ir_firmware_patch.md). Every patch checks the old bytes first."""
import struct, sys, os, hashlib
sys.path.insert(0, 'build/usbmenu2')
from cinit_rle import sections, mkoff

SRC = 'build/usbmenu2/main_usbmenu2.bin'
STOCK = 'main_img.bin'
DST = 'build/irpatch8d/main_irpatch8d.bin'
ELF = 'build/irpatch8d/irpatch8d.out'

d = bytearray(open(SRC, 'rb').read())
st = open(STOCK, 'rb').read()
off = mkoff(sections(d))
offs = mkoff(sections(bytearray(st)))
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
        if s[1] == 1 and (s[2] & 2) and s[5]:
            loads.append((name, s[3], e[s[4]:s[4] + s[5]]))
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


def callp_target(addr, w):
    c = (w >> 7) & 0x1fffff
    if c & 0x100000: c -= 0x200000
    return (addr & ~0x1f) + 4 * c


def retarget_callp(addr, old_target, new_target):
    o = off(addr); w = struct.unpack_from('<I', d, o)[0]
    assert (w >> 2) & 0x1f == 0x04 and (w >> 1) & 1 == 1, 'not CALLP.S2 at %08x: %08x' % (addr, w)
    assert callp_target(addr, w) == old_target, '%08x calls %08x' % (addr, callp_target(addr, w))
    c = (new_target - (addr & ~0x1f)) >> 2
    assert -0x100000 <= c < 0x100000
    nw = (w & ~(0x1fffff << 7)) | ((c & 0x1fffff) << 7)
    assert callp_target(addr, nw) == new_target
    put(addr, struct.pack('<I', nw), 'CALLP %08x -> %08x (%08x -> %08x)' % (old_target, new_target, w, nw))


loads, syms = elf_syms_and_loads(ELF)
# dead regions: must still hold the stock bytes (untouched by phases 5-7) before we overwrite them
REGIONS = [(0xc01dcda0, 0xc01dcea0), (0xc01dcee0, 0xc01dcf00), (0xc01dcf00, 0xc01dd040), (0xc01dd040, 0xc01dd080),
           (0xc02027c0, 0xc0202840)]   # R9 RS R8 R7 R6 (link.cmd)
for name, addr, data in loads:
    assert any(lo <= addr and addr + len(data) <= hi for lo, hi in REGIONS), (name, hex(addr), len(data))
    o, so = off(addr), offs(addr)
    assert d[o:o + len(data)] == st[so:so + len(data)], '%s region was changed by an earlier phase' % name
    put(addr, data, 'new ' + name)

# chain set-up FUN_c01f89d4: per-slot gate and .ZIR load go through the phase-8c hooks
retarget_callp(0xc01f8a00, 0xc01d60e4, syms['ir_gate'])
retarget_callp(0xc01f8a2c, 0xc01dbbe4, syms['ir_load'])
# library type-change budget check: the candidate's load comes from cand_load (one CUSTOMIR per chain)
retarget_callp(0xc01c3d18, 0xc01cdbc4, syms['cand_load'])

open(DST, 'wb').write(d)
base = open(SRC, 'rb').read()
diff = sum(1 for a, b in zip(base, d) if a != b)
print('\n'.join(log))
print('%s: %d bytes, %d bytes differ from phase 7, sha256 %s' % (DST, len(d), diff, hashlib.sha256(d).hexdigest()))

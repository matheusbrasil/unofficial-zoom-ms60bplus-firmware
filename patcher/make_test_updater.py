#!/usr/bin/env python3
"""make_test_updater.py - build the MS-60B+ community TEST firmware updater on your own PC.

FOR TESTING ONLY. Unofficial, not made or supported by ZOOM. It can make your pedal misbehave; read README.md first.

This repository contains no ZOOM code. You supply ZOOM's own official updaters, downloaded from zoom.co.jp:
  1. ZOOM_MS-60B Plus_System_v1.20_Updater.exe      (the firmware that gets patched)
  2. ZOOM_MS-80IR Plus_System_v1.10_Updater.exe     (only its four USB menu pictures are reused)
The script checks both files by SHA-256, applies our own code and data to the MS-60B+ firmware image, and writes
a copy of the MS-60B+ updater carrying the patched image. The result is checked by SHA-256 against the build that
was tested on a real pedal. Nothing is sent to the pedal: you run the resulting updater yourself, exactly like
ZOOM's own (see README.md).

  python make_test_updater.py [--8d] MS60B_UPDATER.exe MS80IR_UPDATER.exe OUT.exe

Default: firmware 8E2 (patch_8d.json, then patch_8e2.json: adds MENU > LIGHT COLOR).
--8d:    the previous firmware 8D only (patch_8d.json).

Python 3.8+, standard library only.
"""
import hashlib
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HEADER = b'D382 System Data  Copyright'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fail(msg):
    sys.exit('ERROR: ' + msg + '\nNothing was written.')


def find_container(exe):
    """The firmware container inside an updater: a 0x100-byte header (text, then slots of 0x50 bytes from +0x68:
    name[4], offset in the container, length incl. the section header, flash address, flash length; spaces from
    +0xE0), followed by the sections. Slots start before +0xE0 only; the first section header follows at +0x100."""
    i = exe.find(HEADER)
    if i < 0 or exe.find(HEADER, i + 1) >= 0:
        fail('firmware container not found exactly once in the updater')
    slots = {}
    for s in range(i + 0x68, i + 0xE0, 0x50):
        name = exe[s:s + 4]
        if not (name.isalpha() and name.isupper()):
            break
        fo, fl = struct.unpack_from('<II', exe, s + 4)
        slots[name.decode()] = (fo, fl)
    if 'MAIN' not in slots:
        fail('no MAIN section in the container')
    return i, slots


def main_section(exe, cont, slots):
    """-> (offset of the MAIN section header in exe, body length, used length)."""
    fo, fl = slots['MAIN']
    h = cont + fo
    if exe[h:h + 12] != b'ZOOMD382MAIN':
        fail('MAIN section header not where expected')
    body_len, used = struct.unpack_from('<II', exe, h + 12)
    return h, body_len, used


def ais_sections(img):
    """AIS boot stream: section-load records (address, size, file offset of the data)."""
    p, out = 4, []
    while p < len(img):
        op = struct.unpack_from('<I', img, p)[0]
        p += 4
        if op == 0x5853590D:
            n = struct.unpack_from('<I', img, p)[0] >> 16
            p += 4 + 4 * n
        elif op == 0x58535901:
            a, s = struct.unpack_from('<II', img, p)
            p += 8
            out.append((a, s, p))
            p += (s + 3) & ~3
        elif op == 0x58535906:
            break
        # other words (e.g. AIS function-call arguments) are stepped over one at a time; the result is
        # checked by SHA-256 anyway
    return out


def offset_fn(img):
    secs = ais_sections(img)

    def off(addr, n):
        for a, s, o in secs:
            if a <= addr and addr + n <= a + s:
                return o + addr - a
        fail('address %08x (+%d) is not inside one AIS section' % (addr, n))
    return off


def main():
    args = sys.argv[1:]
    name = 'patch_8e2.json'
    if args[:1] == ['--8d']:
        name, args = 'patch_8d.json', args[1:]
    if len(args) != 3:
        sys.exit(__doc__)
    p60, p80, out_path = args
    chain = [json.load(open(os.path.join(HERE, name), encoding='utf-8'))]
    while 'extends' in chain[0]:          # apply the parent phase first
        chain.insert(0, json.load(open(os.path.join(HERE, chain[0]['extends']), encoding='utf-8')))
    base, want = chain[0]['base'], chain[-1]['result']
    print('Building:', chain[-1]['name'])
    if os.path.exists(out_path):
        fail('%s already exists; choose a new output name' % out_path)

    e60 = open(p60, 'rb').read()
    e80 = open(p80, 'rb').read()
    if sha(e60) != base['ms60bplus_updater_sha256']:
        fail('%s is not ZOOM\'s official MS-60B+ System v1.20 updater (SHA-256 differs)' % p60)
    if sha(e80) != base['ms80irplus_updater_sha256']:
        fail('%s is not ZOOM\'s official MS-80IR+ System v1.10 updater (SHA-256 differs)' % p80)

    c60, slots60 = find_container(e60)
    h60, body60, used60 = main_section(e60, c60, slots60)
    img = bytearray(e60[h60 + 0x100:h60 + 0x100 + used60])
    c80, slots80 = find_container(e80)
    h80, _, used80 = main_section(e80, c80, slots80)
    img80 = e80[h80 + 0x100:h80 + 0x100 + used80]
    if sha(img) != base['ms60bplus_main_sha256'] or sha(img80) != base['ms80irplus_main_sha256']:
        fail('firmware image inside an updater is not the expected one')

    off, off80 = offset_fn(img), offset_fn(img80)
    for spec in chain:
        for c in spec.get('copy_from_ms80irplus', []):
            n = c['len']
            d, s = off(int(c['addr'], 16), n), off80(int(c['ms80irplus_addr'], 16), n)
            img[d:d + n] = img80[s:s + n]
        for r in spec['patch']:
            b = bytes.fromhex(r['bytes'])
            d = off(int(r['addr'], 16), len(b))
            img[d:d + len(b)] = b
        if sha(img) != spec['result']['main_sha256']:
            fail('patched image does not match the tested build (%s)' % spec['name'])

    # MAIN section: same length; the header carries a big-endian byte sum of the used body at +0xFC
    out = bytearray(e60)
    out[h60 + 0x100:h60 + 0x100 + used60] = img
    struct.pack_into('>I', out, h60 + 0xFC, sum(img) & 0xFFFFFFFF)
    end60 = h60 + 0x100 + body60          # MAIN is the last section
    if sha(bytes(out[c60:end60])) != want['container_sha256'] or sha(bytes(out)) != want['updater_sha256']:
        fail('rebuilt updater does not match the tested build')
    with open(out_path, 'xb') as f:
        f.write(out)
    print('OK: wrote %s\n    SHA-256 %s (matches the tested build)\n'
          'FOR TESTING ONLY - read README.md before running it. It is not signed by ZOOM.' % (out_path, want['updater_sha256']))


if __name__ == '__main__':
    main()

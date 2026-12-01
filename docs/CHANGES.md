# Changes against the official MS-60B+ firmware 1.20

FOR TESTING ONLY. Addresses are the firmware's run-time addresses (the MAIN image loads at 0xC01AE2E0). Every
change lives in the MAIN section; the bootloader, INFO, settings and file system are untouched. The image keeps
its exact length: new code goes into regions that are never executed in 1.20, so nothing moves.

`patcher/patch_8d.json` holds 20 runs of our own bytes (1,200 B in total) plus 4 references to MS-80IR+ menu
pictures (2,040 B), which the patcher copies from your own MS-80IR+ 1.10 updater.

## Phase 5: USB audio interface

The USB audio streaming code is in 1.20 but switched off: the mode getter always returns 0, and the per-block
runner never calls the streaming stages. The MS-80IR+ 1.10 runs the same code with three more calls.

| Address | Bytes | Change |
|---|---|---|
| c01fc2db | 1 | USB audio mode getter (c01fc2d8) returns 1 instead of 0 (`MVK.L1 0,A4` -> `MVK.L1 1,A4`). |
| c01dc6a1 | 31 | 32-byte hook over dead code at c01dc6a0 (inside the never-called user-IR loader c01dc698). It runs the original -3.8 dB trim c0294520, then USB OUT read c021e894, mix c021e9f4 and USB IN write c021e880: the MS-80IR+ order. Source: `src/phase5-usb-audio/stub.asm`. |
| c0294359 | 3 | Per-block runner: `CALLP c0294520` at c0294358 now calls the hook c01dc6a0. |

## Phase 7: USB MONITOR and USB REC GAIN in the MENU

The MENU list grows from 20 to 22 entries. The two new items use the firmware's own single-value setting screen
(the one behind OUTPUT VOLUME), as on the MS-80IR+.

| Address | Bytes | Change |
|---|---|---|
| c022e620 | 288 | New item handlers (get/set/draw for both items), in the unused old item 2/3 routines c022e620-c022e73f. Source: `src/phase7-usb-menu/usbmenu.c`. |
| c02037e0 | 191 | New item descriptors, the new 22-entry MENU list (at c0203828) and the item strings, in dead code c02037e0-c020389f. |
| c0239845, c022e755 | 5 + 5 | The two item routines return the new descriptors (MVK/MVKH constants). |
| c0208055, c02084c5, c02085b5 | 5 each | The three references to the old MENU list (c028af78) point to the new list. |
| c0203293 | 3 | Back/confirm: item ids 2-6 (was 4-6) return to the MENU list, like OUTPUT VOLUME. |
| c029a0b9 | 1 | Initial MENU list length (RAM c0296664, in the compressed .cinit data) 20 -> 22. |
| c025d250, c025d55c, c025d868, c025d958 | 780, 780, 240, 240 | The two 78x77 pictures and two 40x45 labels of the items, copied from the MS-80IR+ 1.10 firmware (c025f3c8, c025f6d8, c0266030, c0266120) into the unused old item pictures. Not stored here: the patcher reads them from your MS-80IR+ updater. |

USB MONITOR: 0-100, 50 at power-on, not saved (MS-80IR+ behaviour: a linear crossfade per side). USB REC GAIN:
-15..+15 dB, stored in settings field 8.

## Phase 8D: custom IR support (for the CUSTOMIR effects)

In 1.20 a .ZIR file is loaded only for effects in the BASS AMP group, and ZOOM allows one amp per patch. The CUSTOMIR
effects (ids 0x0900A002-4, SFX group, class 0x80) need their .ZIR, and the amp's own cabinet has to step aside.

| Address | Bytes | Change |
|---|---|---|
| c01dcee0 | 208 | `import_stub`: the on-pedal WAV import driver (SysEx 64 27, never used on the MS-60B+) now returns its own error code -1 at once. The rest of the run is new code (`ir_gate` at c01dcf00) in the driver's now-dead body. |
| c01dcda0 | 256 | `ir_load`, in the dead WAV converter c01dcd90. Its table of per-amp cabinet gains, `cab_inv` (c01dcf80), is part of the c01dcee0 run. |
| c01dd040 | 64 | `cand_load`. |
| c02027c0, c020283c | 116 + 4 | `cir_in_chain`: is a CUSTOMIR in another slot of the chain? Placed in a dead routine. |
| c01f8a00 | 3 | Chain set-up: the per-slot gate `CALLP c01d60e4` -> `ir_gate`. CUSTOMIR ids pass, so their .ZIR loads; everything else is stock. |
| c01f8a2c | 3 | Chain set-up: the .ZIR load `CALLP c01dbbe4` -> `ir_load`. While a CUSTOMIR is in the chain, amp slots get neutral impulses scaled by 1/(that amp's cabinet make-down gain), so the cabinet path is flat at the same level. Otherwise the load is stock. |
| c01c3d18 | 3 | Effect library budget check: `CALLP c01cdbc4` -> `cand_load`. A second CUSTOMIR in a chain reads as load ~1000, so the stock 270 budget check refuses it. Changing the existing CUSTOMIR slot to another CUSTOMIR stays allowed. |

Sources: `src/phase8d-customir/` (`irpatch8d.c`, `cand.asm`, `scan.asm`, `stub.asm`, `link.cmd`).

## Checks

- `patcher/make_test_updater.py` verifies:
  - the SHA-256 of both input updaters and of both firmware images inside them;
  - the patched image, the rebuilt firmware container and the output updater, each against the build tested on
    the pedal.
- The container's MAIN section byte sum is recomputed the same way ZOOM's updater format defines it. Slot table,
  INFO section and sizes are unchanged.

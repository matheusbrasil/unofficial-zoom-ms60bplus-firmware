# Patch sources (reference)

Our own source for the changes in `docs/CHANGES.md`. Built with TI C6000 code generation tools 8.5.0
(`cl6x -mv6740 --abi=eabi -O2`, `lnk6x` with each folder's `link.cmd`, which pins every symbol to a fixed firmware
address). The `build.py` scripts are how the changes were placed into a firmware image during development; they
expect a local working tree and are kept for reference. To make the test updater, use `patcher/` instead.

- `phase5-usb-audio/`: the 32-byte USB audio hook (`stub.asm`).
- `phase7-usb-menu/`: USB MONITOR / USB REC GAIN handlers (`usbmenu.c`), placement script, .cinit helper. The
  item pictures are ZOOM's (from the MS-80IR+ firmware) and are not included; the patcher copies them from your
  own MS-80IR+ updater.
- `phase8d-customir/`: `ir_gate`, `ir_load` and the cabinet gain table (`irpatch8d.c`), `cand_load` (`cand.asm`),
  `cir_in_chain` (`scan.asm`), the import stub (`stub.asm`).
- `phase8e-lightcolor/`: MENU > LIGHT COLOR (`ledcolor.c`: the colour wrapper, the item's handlers and
  descriptor, the 23-entry MENU list). `gen_data.py` draws the item's label and picture from our own 5x7 font and
  writes `leddata.asm`; no ZOOM graphics.

MIT license (see `LICENSE`). FOR TESTING ONLY.

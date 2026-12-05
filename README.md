# Unofficial ZOOM MS-60B+ community test firmware (8E2)

> **FOR TESTING ONLY.** This is an unofficial, experimental modification of the ZOOM MS-60B+ firmware 1.20. It is
> not made, endorsed or supported by ZOOM Corporation. Installing it may void your warranty, and a bad or
> interrupted update can leave the pedal unusable until it is restored. It was tested on one pedal only. Use it
> only if you accept that risk and know how to restore the official firmware (see below).

This repository does **not** contain ZOOM's firmware or updaters. It holds only our own changes, about 2.8 KB, and
a script that applies them on your PC to the official updater you download from ZOOM. The result is a test copy
of ZOOM's MS-60B+ updater that you then run yourself.

## What it adds to the official firmware 1.20

| Feature | What changes for you |
|---|---|
| **USB audio interface** | The pedal becomes a 2-in / 2-out USB audio device (44.1 kHz, 32-bit) next to its USB-MIDI port. It uses the standard USB Audio class, so Windows' and Android's built-in drivers work. Playback is mixed with the live bass at the outputs; the processed bass can be recorded. The code was already in the firmware but switched off; it is the same as on the MS-80IR+. |
| **MENU > USB MONITOR** | Balance between the live bass and USB playback, 0-100 (50 at power-on, not saved), same law as the MS-80IR+. |
| **MENU > USB REC GAIN** | Recording level for USB, -15..+15 dB, saved with the settings. Same screen and pictures as on the MS-80IR+. |
| **Custom IR support** | Makes the [CUSTOMIR1/2/3 effects](https://github.com/matheusbrasil/customir) work: the pedal loads each one's IR file. While a CUSTOMIR is in a patch, the amp's own cabinet becomes neutral at the same level (its Cabinet knob then does nothing); it comes back when the CUSTOMIR is removed. Only one CUSTOMIR per patch. |
| **MENU > LIGHT COLOR** (new in 8E2) | Keeps the display backlight in one colour of your choice instead of changing with each effect type and screen: AUTO (stock behaviour) or WHITE, RED, ORANGE, YELLOW, GREEN, CYAN, TEAL, BLUE, VIOLET, PINK. The knob previews each colour. The tuner keeps its own colours (white, green when in tune). MENU > BACKLIGHT NORMAL/BRIGHT still sets the brightness. Saved with the settings. |
| Removed | The on-pedal WAV-to-IR import command (SysEx 64 27), an unused leftover of the MS-80IR+ code that no ZOOM app uses on the MS-60B+. Its space holds the custom-IR and LIGHT COLOR code. |

Everything else is unchanged: effects, patches, settings, MIDI, the bootloader and the file system. The changes
are listed site by site in [docs/CHANGES.md](docs/CHANGES.md), and our patch source is in [src/](src/).

## Building the test updater

You need Python 3.8 or later, and two official ZOOM updaters (free from zoom.co.jp, product support pages):

- `ZOOM_MS-60B Plus_System_v1.20_Updater.exe`: the firmware that gets patched;
- `ZOOM_MS-80IR Plus_System_v1.10_Updater.exe`: only its four USB menu pictures are reused (2 KB), so they are
  taken from your copy instead of being stored here.

```
python patcher/make_test_updater.py "ZOOM_MS-60B Plus_System_v1.20_Updater.exe" "ZOOM_MS-80IR Plus_System_v1.10_Updater.exe" "ZOOM_MS-60B Plus_8E2_TEST_Updater.exe"
```

The script checks both inputs by SHA-256 and refuses anything else. It applies `patcher/patch_8d.json`, then
`patcher/patch_8e2.json`, and checks the result against the build that was tested on a real pedal. To build the
previous firmware 8D (without LIGHT COLOR), add `--8d` before the file names. It never contacts the pedal and never overwrites a
file. Only the MAIN firmware section changes. The bootloader is not touched, and neither is the INFO section. The
output is not signed by ZOOM, so Windows SmartScreen may warn when you run it.

Expected SHA-256 of the output:
- 8E2 (default): `36585f8585e90189813bdf2721fbd1d6917b4763cfbb905654d0797db576df89`
- 8D (`--8d`): `45a6a366eefdf005b200796395eca3c878341035d48211c5dfbcca79cbb75992`

## Installing

Run the test updater exactly as ZOOM's update guide describes for the official one, with the pedal powered over
USB from the computer. If the updater stops partway, leave the pedal connected and run it again; on the test pedal
a second run completed normally. Afterwards, MENU > VERSION shows a CHECKSUM other than the stock 4372. The value
also depends on the effects and patches stored on the pedal. Coming from 8D, the new MENU > LIGHT COLOR item
right after BACKLIGHT shows that 8E2 is running.

## Going back to the official firmware

- Run ZOOM's official `ZOOM_MS-60B Plus_System_v1.20_Updater.exe`. MENU > VERSION shows CHECKSUM 4372 again.
- If the pedal no longer starts normally: hold the ADD and MENU knobs together while plugging in USB. The
  bootloader, which this firmware does not change, starts in update mode, and the official updater can then run.

Both routes were tested on the test pedal.

## Tested, and not tested

Tested on one MS-60B+ (firmware 1.20, 2026-11-28 to 2026-12-05):
- install and restore by both routes;
- USB audio: Windows' built-in driver recognises the playback and recording devices; playback and recording were
  used on an Android phone;
- both menu items;
- all three CUSTOMIR effects, the neutral cabinet, and the one-CUSTOMIR rule;
- LIGHT COLOR: every colour, the fixed colour across effects and menus, NORMAL/BRIGHT, the tuner, and the choice
  kept across a power cycle.

Not tested:
- ASIO and latency on Windows (ZOOM's own MS-80IR+ driver does not bind to this pedal);
- long sessions;
- whether USB REC GAIN survives a power cycle;
- other MS Plus models. Do not use it on an MS-50G+ or MS-70CDR+; the patcher only accepts the MS-60B+ updater.

## How this was made

The firmware was studied offline, from the official updater and a backup of the test pedal. Each change was built
with TI's C6000 compiler and checked byte by byte before it went to the pedal. The full analysis is published
separately in [firmware-ms60bplus-analysis](https://github.com/matheusbrasil/firmware-ms60bplus-analysis): how the firmware works, the safe
way to change it, how to add features (these phases are its worked examples), and the tools.

## Credits

- [thammer/stomphacks](https://github.com/thammer/stomphacks) (MIT, Thomas Hammer): its documentation of the
  .ZD2 effect format and effect ABI was the starting point for understanding the effect host that the custom-IR
  support hooks into, and its safety rules (fail-closed transfers, Auto Save off, no saved test patches) were
  followed throughout. The CUSTOMIR effects are built and installed with its tools. No StompHacks code is in this
  repository.
- [thammer/zoom-explorer](https://github.com/thammer/zoom-explorer) (MIT): its documentation of the MS Plus SysEx
  protocol was used in the analysis: device identity, the command list and the patch parameter layout. No
  zoom-explorer code is in this repository.
- Both build on [mungewell/zoom-zt2](https://github.com/mungewell/zoom-zt2).
- The LIGHT COLOR item uses the firmware's own colour palette and setting screen; its label and picture are our
  own drawing.
- The USB audio code and the two menu items reuse code that ZOOM ships in the MS-60B+ firmware and the MS-80IR+.
  The patcher takes those parts from your own copies of ZOOM's updaters.

## License and trademarks

Our patch data, sources and scripts are under the MIT license (`LICENSE`). They contain no ZOOM code. ZOOM and
MS-60B+ are trademarks of ZOOM Corporation, used here only to say what this works with.

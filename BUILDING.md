# Building Dab FX

How to build the game from this repository, and what is where. To just play,
take a release: see the [README](README.md#getting-started).

## Prerequisites

- a Bash shell (Git Bash works on Windows);
- the AVR GCC toolchain with avr-libc, on the `PATH` or unpacked so that
  `deps/avr/bin/avr-g++` exists. The release uses Arduino's
  7.3.0-atmel3.6.1-arduino7, which the Arduino IDE installs with its AVR
  boards;
- Python 3 with NumPy and Pillow.

The Arduino core and Arduboy2 sources are included.

## The game

From the repository root:

| What | Command |
|---|---|
| Both firmwares, with their sizes | `bash src/build.sh` |
| The packages, `build/DabFX.arduboy` and `build/DabFX-FXC-Mini.arduboy` | `python src/package.py` |

If you edit the Arduino core or Arduboy2, delete `build/obj` before
rebuilding.

### Two firmwares

The boards select their flash chip on different pins, so each needs its own
compile:

| Firmware | Board | Flash chip select | Flag | `device` in the package |
|---|---|---|---|---|
| `DabFX-FX.hex` | Arduboy FX | PD1 | `CART_CS_SDA` (the default) | `ArduboyFX` |
| `DabFX-Mini.hex` | Arduboy FX-C, Arduboy Mini | PE2 | `CART_CS_HWB` | `ArduboyMini` |

The flags are the ones the ArduboyFX library uses. Both firmwares read the
same `DabFX-data.bin`. `DabFX.arduboy` holds both; `DabFX-FXC-Mini.arduboy`
holds only the second, for tools that install the first binary they find
whatever the board.

## The art and sound

The generated data is in the repository, so this is only needed after changing
the choreography, the stage or the beat. Install
[requirements.txt](requirements.txt) (it adds SciPy), then:

| What | Command |
|---|---|
| Every frame and the audio, `build/DabFX-data.bin` and `build/assets.h` | `python src/compile_art.py` |
| The small animation built into the program, `build/lite.h` | `python src/tiny.py` |
| The README's banner | `python tools/banner.py` |
| GitHub's link preview, `docs/social.png` (uploaded by hand: Settings > Social preview) | `python tools/social.py` |

Then build and package as above. To replace the beat, pass `compile_art.py` a
stereo 16-bit WAV of at least 16 seconds; the clock and the chart assume
120 BPM. Keep the firmware under 28,672 bytes.

## Project layout

| Path | What |
|---|---|
| [`src/DabFX.cpp`](src/DabFX.cpp) | the game: player, note chart, scoring, drawing |
| [`src/dance.py`](src/dance.py) | the dancer: poses, joints, timing curves, clothing |
| [`src/scene.py`](src/scene.py) | the stage: moon, skyline, stars, logo |
| [`src/compile_art.py`](src/compile_art.py) | the camera, and the FX data file |
| [`src/tiny.py`](src/tiny.py) | the backup animation for a program with no FX data |
| `src/beat.pcm` | the loop: 16 seconds, unsigned 8-bit mono, 12,000 Hz |
| `src/stills/` | the package's 128x64 screenshots, from the Ardens emulator |
| [`deps/`](deps/) | Arduboy2 and the Arduino core, see [CREDITS.md](CREDITS.md) |
| [`docs/`](docs/) | the README's pictures |
| `build/` | build output; only the generated data is in git |

The frames are 1,024 bytes each, in the OLED's page order: 240 for the title,
960 for the show, 60 for idling, and 300 live dabs at each of two sizes. The
graphics and audio are read by offset, so the program and its data file must
come from the same build.

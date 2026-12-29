# Building Dab FX

For installation instructions, see the [README](README.md#getting-started).
For the Timer 4 fix and the speaker test, see [Sound in version 1.1](BUILD.md#sound-in-version-11).

## Prerequisites

- a Bash shell (Git Bash works on Windows)
- the AVR GCC toolchain with avr-libc, on the `PATH` or unpacked so that
  `deps/avr/bin/avr-g++` exists. The release uses Arduino's
  7.3.0-atmel3.6.1-arduino7, which the Arduino IDE installs with its AVR
  boards
- Python 3 with NumPy and Pillow. The release uses Python 3.12.

The Arduino core and Arduboy2 sources are included.

## The game

Run both commands from the repository root.

| What | Command |
|---|---|
| Compile `build/DabFX.hex` and report flash and RAM use | `bash src/build.sh` |
| Create `build/DabFX.arduboy` and `build/SHA256SUMS.txt` | `python src/package.py` |

If you edit the Arduino core or Arduboy2, delete `build/obj` before
rebuilding.

### One firmware for all three boards

`beginFlash()` checks the pin directions left by the bootloader. It selects
PE2 for the FX-C and Mini when PE2 is an output and PD1 is an input. Otherwise
it uses PD1 for the FX. The package lists a single `ArduboyFX` binary, so tools
that load the first entry get the same firmware on every board.

Keep `DabFX.hex` and `DabFX-data.bin` together. The game uses page `0xE000`
for a standalone upload or the page supplied by the cart loader. If the
`DABFX-01` marker is missing, it falls back to the built-in animation and
beat cues.

## Browser arcade

GitHub Pages serves `main` from `/docs`. Preview it locally with
`python -m http.server 8000 --directory docs --bind 127.0.0.1` and open
[localhost:8000](http://localhost:8000/). The player needs WebGL 2 and
WebAssembly. All files are served locally, including the emulator and font.

For a new release, copy the packaged `build/DabFX.arduboy` to
`docs/arcade/DabFX.arduboy`. Check its SHA-256 against the release and
update the `?v=` values in `docs/index.html`, `docs/arcade/player.html`
and `docs/arcade/player.js`. Test Play, Jam, sound and pause before pushing.
Run `python tools/arcade.py` to redraw the arcade graphics if needed.

## The art and sound

The generated data is in the repository, so this is only needed after changing
the choreography, the stage or the beat. Install the pinned dependencies
with `python -m pip install -r requirements.txt` before regenerating the data.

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
| `src/stills/` | the package's 128×64 screenshots from Ardens. Refresh all three PGM files after major art changes. |
| [`deps/`](deps/) | Arduboy2 and the Arduino core, see [CREDITS.md](CREDITS.md) |
| [`docs/`](docs/) | the README's pictures |
| `build/` | build output; only the generated data is in git |

The dancer's silhouette is drawn on a 9× grid and reduced to one bit per pixel.
Each frame occupies 1,024 bytes in OLED page order. There are 240 for the title,
960 for the show, 60 for idling, and 300 live dabs at each of two sizes. The
graphics and audio are read by offset, so the program and its data file must
come from the same build.

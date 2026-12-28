# Dab FX 1.1

Use the same `DabFX.arduboy` for the Arduboy FX, FX-C and Mini. It contains the program, 2 MiB of FX data, a cart image and screenshots. See the [installation instructions](README.md#getting-started) to play it or the [build reference](BUILDING.md) to modify it.

## Controls

- Press A at the title to play. Tap Left or Right when the matching arrow reaches the bracket. There are 59 notes across 16 bars, after a four-beat count-in.
- A hit within three frames earns 100 points. A hit within seven frames earns 60. Missing or facing the wrong way breaks the chain. A perfect round scores 5,900. A retries and B returns to the title. Best scores last until reset.
- Press B at the title for a looping 16-second performance. Left and Right trigger a live dab. A switches to half speed. Up freezes the image so Left and Right can step it. Press Up again to resume or B to exit.
- Down toggles audio for this session. The game reads the system audio preference at startup and never writes flash or EEPROM.

## Sound in version 1.1

The ATmega32U4 shares compare output bits between `TCCR4A` and `TCCR4C`. Version 1.0 cleared `TCCR4C` after setting `TCCR4A`, which could disconnect both PWM outputs. Version 1.1 clears `TCCR4C` first and sets `TCCR4A` to `0x42` just before starting Timer 4. See the ATmega16U4/32U4 datasheet, section 15.12.3 and Table 15-6.

1. Wait for the title to appear. Press **Down** if you need to turn on sound.
2. Hold **Up** briefly. You should see **GPIO TEST** and hear a 2 kHz tone. The Timer 3 sample interrupt drives PC6 and PC7 in opposite directions while Timer 4 is stopped.
3. Release **Up** to restore PWM and return to the music.

If only the test tone works, the piezo and direct GPIO path are working. Check the PWM outputs and FX audio stream next. A unit running the HEX without FX data plays short beat cues in place of the full track.

## Build with the supplied art

Use a Bash shell with the AVR GCC toolchain, avr-libc, Python 3, NumPy and Pillow installed. The release used Python 3.12 and Arduino AVR GCC 7.3.0-atmel3.6.1-arduino7. Put the AVR tools in PATH or place the extracted compiler under deps/avr so deps/avr/bin/avr-g++ exists. The required Arduino and Arduboy2 sources are included.

From the extracted project root run

```sh
bash src/build.sh
python3 src/package.py
```

The outputs are `build/DabFX.arduboy` and its checksum in `build/SHA256SUMS.txt`. If you edit the Arduino core or Arduboy2, delete `build/obj` before rebuilding.

## Rebuild the choreography

Install the packages in requirements.txt and run the following from the same root.

```sh
python3 src/compile_art.py
python3 src/tiny.py
bash src/build.sh
python3 src/package.py
```

- src/dance.py defines the poses, joints, timing curves and clothing contours. The drawing code supersamples each silhouette on a 9× grid and resolves it to one bit.
- src/scene.py draws the stage, skyline, stars and logo.
- src/compile_art.py sequences the camera and assembles the FX data. Frames are 1,024 bytes in OLED page order. The menu uses 240 frames, the show uses 960, idle uses 60 and live dabs use 300 frames each at two scales.
- src/beat.pcm is the original arcade loop generated with OpenAI Sound, edited and mastered for the game. It is 16 seconds of unsigned 8-bit mono audio at 12,000 Hz. A new stereo 16-bit WAV of at least 16 seconds can be passed to compile_art.py instead. The clock and chart assume 120 BPM.
- src/tiny.py generates the compact HEX-only backup from the same poses and beat. Keep its output and the firmware together under 28,672 bytes.
- src/DabFX.cpp contains the player, score logic, note chart and rendering loop. The ATmega reads one full frame and one 200-sample audio block per tick. Timer 3 advances the audio clock. Timer 4 drives the speaker. The paired graphics and audio data must stay together.
- src/stills contains 128×64 screenshots from Ardens. Replace the three PGM images after any substantial art changes.

## Third-party components

The bundled Arduboy2 6.0.0 source comes from [MLXXXp/Arduboy2](https://github.com/MLXXXp/Arduboy2/tree/bc460a2cff1a3e116880991aa2f88bae4b2e3160). See deps/Arduboy2-master/LICENSE.txt for notices.

The core, Leonardo variant and EEPROM sources come from [ArduinoCore-avr 1.8.8](https://github.com/arduino/ArduinoCore-avr/tree/11b9130371e8447920edb65a75706a6c951e51fc). Source notices and GNU LGPL texts are included under deps. The build scripts permit recompiling and relinking with a modified library.

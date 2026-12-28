#!/usr/bin/env bash
# Run from the project root. Dependencies listed in BUILD.md
set -euo pipefail
export PATH="$PWD/deps/avr/bin:$PATH"
mkdir -p build/obj
base=deps/ArduinoCore-avr-master
core=$base/cores/arduino
ard=deps/Arduboy2-master/src
flags=(-mmcu=atmega32u4 -Os -g -flto -ffunction-sections -fdata-sections -DF_CPU=16000000L -DARDUINO=10819 -DARDUINO_AVR_LEONARDO -DARDUINO_ARCH_AVR -DUSB_VID=0x2341 -DUSB_PID=0x8036 '-DUSB_PRODUCT="Arduboy"' -I"$core" -I"$base"/variants/leonardo -I"$base"/libraries/EEPROM/src -I"$ard" -Ibuild)
objects=()
for f in "$core"/{wiring.c,hooks.c,wiring_digital.c,abi.cpp,main.cpp,PluggableUSB.cpp,CDC.cpp,USBCore.cpp,Print.cpp,Stream.cpp,WString.cpp,new.cpp} "$ard"/Arduboy{2,2Core,2Audio,2Data}.cpp src/DabFX.cpp; do
  obj=build/obj/$(basename "$f").o
  objects+=("$obj")
  if [[ "$obj" -nt "$f" && "$f" != src/DabFX.cpp ]]; then continue; fi
  if [[ "$f" == *.cpp ]]; then
    avr-g++ "${flags[@]}" -std=gnu++11 -fno-exceptions -fno-threadsafe-statics -fno-use-cxa-atexit -c "$f" -o "$obj"
  else
    avr-gcc "${flags[@]}" -std=gnu11 -c "$f" -o "$obj"
  fi
done
avr-g++ -mmcu=atmega32u4 -Os -flto -fuse-linker-plugin -Wl,--gc-sections "${objects[@]}" -lm -o build/DabFX.elf
avr-objcopy -O ihex -R .eeprom build/DabFX.elf build/DabFX.hex
avr-size -C --mcu=atmega32u4 build/DabFX.elf
avr-objdump -d build/DabFX.elf > build/firmware.asm

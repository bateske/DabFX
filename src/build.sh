#!/usr/bin/env bash
# Run from the project root. Dependencies listed in BUILD.md
set -euo pipefail
export PATH="$PWD/deps/avr/bin:$PATH"
mkdir -p build/obj
base=deps/ArduinoCore-avr-master
core=$base/cores/arduino
ard=deps/Arduboy2-master/src
flags=(-mmcu=atmega32u4 -Os -g -flto -ffunction-sections -fdata-sections -DF_CPU=16000000L -DARDUINO=10819 -DARDUINO_AVR_LEONARDO -DARDUINO_ARCH_AVR -DUSB_VID=0x2341 -DUSB_PID=0x8036 '-DUSB_PRODUCT="Arduboy"' -I"$core" -I"$base"/variants/leonardo -I"$base"/libraries/EEPROM/src -I"$ard" -Ibuild)
# One firmware per flash wiring: the FX selects its flash chip on PD1, the FX-C and Mini on PE2.
build() {
  local name=$1; shift
  local out=build/obj/$name objects=() f obj
  mkdir -p "$out"
  for f in "$core"/{wiring.c,hooks.c,wiring_digital.c,abi.cpp,main.cpp,PluggableUSB.cpp,CDC.cpp,USBCore.cpp,Print.cpp,Stream.cpp,WString.cpp,new.cpp} "$ard"/Arduboy{2,2Core,2Audio,2Data}.cpp src/DabFX.cpp; do
    obj=$out/$(basename "$f").o
    objects+=("$obj")
    if [[ "$obj" -nt "$f" && "$f" != src/DabFX.cpp ]]; then continue; fi
    if [[ "$f" == *.cpp ]]; then
      avr-g++ "${flags[@]}" "$@" -std=gnu++11 -fno-exceptions -fno-threadsafe-statics -fno-use-cxa-atexit -c "$f" -o "$obj"
    else
      avr-gcc "${flags[@]}" "$@" -std=gnu11 -c "$f" -o "$obj"
    fi
  done
  avr-g++ -mmcu=atmega32u4 -Os -flto -fuse-linker-plugin -Wl,--gc-sections "${objects[@]}" -lm -o "build/$name.elf"
  avr-objcopy -O ihex -R .eeprom "build/$name.elf" "build/$name.hex"
  echo "== $name"
  avr-size -C --mcu=atmega32u4 "build/$name.elf"
  avr-objdump -d "build/$name.elf" > "build/$name.asm"
}
build DabFX-FX -DCART_CS_SDA
build DabFX-Mini -DCART_CS_HWB

# Credits and third-party terms

Dab FX's code, documentation and art are under the [MIT licence](LICENSE).
The parts below are other people's work and keep their own terms.

| Component | Source | Terms |
|---|---|---|
| Arduboy2 6.0.0, in `deps/Arduboy2-master` | [MLXXXp/Arduboy2](https://github.com/MLXXXp/Arduboy2/tree/bc460a2cff1a3e116880991aa2f88bae4b2e3160) | BSD 3-clause and others: see its [LICENSE.txt](deps/Arduboy2-master/LICENSE.txt), which also ships inside every `.arduboy` file |
| The Arduino core, Leonardo variant and EEPROM library 1.8.8, in `deps/ArduinoCore-avr-master` | [arduino/ArduinoCore-avr](https://github.com/arduino/ArduinoCore-avr/tree/11b9130371e8447920edb65a75706a6c951e51fc) | GNU LGPL and GPL, as each file's notice says; the texts are in [deps/](deps/) |

The build scripts let you recompile and relink the game with a modified copy
of either library.

## The beat

`src/beat.pcm` is an original loop generated with OpenAI Sound, then edited
and mastered for the Arduboy's speaker.

## Browser arcade

The cabinet and player integration are adapted from Kevin Bates's
[Ardublade arcade](https://github.com/bateske/Ardublade/tree/eb6cdbb68a907ddd7060c128bfbe73572ce9be99/docs/arcade)
under the same [MIT license](LICENSE).

* Peter Brown's [Ardens Player v0.25.16](https://github.com/tiberiusbrown/Ardens/releases/tag/v0.25.16) runs the cartridge in the browser under the [MIT license](docs/arcade/vendor/LICENSE.txt).
* [Jersey 10](https://github.com/scfried/soft-type-jersey) by the Soft Type Project Authors is included under the [SIL Open Font License 1.1](docs/arcade/vendor/OFL.txt).

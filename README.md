<a id="readme-top"></a>

<div align="center">

<a href="https://github.com/bateske/DabFX">
  <img src="docs/banner.gif" alt="The DAB FX logo beside a dancer dabbing left and right in front of a full moon, over a city skyline, while arrows slide into a box on the beat" width="100%">
</a>

<h3>A pocket rhythm game for the Arduboy FX</h3>

<p>
  Tap Left or Right on the beat and dab under the rooftop moon.<br>
  Full-screen animation at 60 frames a second and real sampled music, on an 8-bit chip with 2.5 KB of RAM.
</p>

[![Release][release-shield]][release-url] [![Stars][stars-shield]][stars-url] [![Forks][forks-shield]][forks-url] [![Issues][issues-shield]][issues-url] [![MIT License][license-shield]][license-url]

[![Platform][platform-shield]][arduboy-url] [![Boards][boards-shield]](#getting-started) [![Program][flash-shield]](#how-it-works) [![FX data][data-shield]](#how-it-works) [![RAM][ram-shield]](#how-it-works)

<p>
  <a href="https://www.youtube.com/shorts/vbCkCsyrfgI"><strong>▶ Watch the launch video</strong></a>
  ·
  <a href="https://github.com/bateske/DabFX/releases/latest"><strong>Download the game »</strong></a>
  <br>
  <br>
  <a href="#the-modes">The modes</a>
  ·
  <a href="#getting-started">Put it on an Arduboy</a>
  ·
  <a href="BUILDING.md">Building it</a>
  ·
  <a href="https://github.com/bateske/DabFX/issues/new?labels=bug">Report a bug</a>
</p>

</div>

<details>
  <summary><strong>Table of contents</strong></summary>
  <ol>
    <li><a href="#about-the-game">About the game</a>
      <ul>
        <li><a href="#features">Features</a></li>
        <li><a href="#built-with">Built with</a></li>
      </ul>
    </li>
    <li><a href="#the-modes">The modes</a>
      <ul>
        <li><a href="#play">Play</a></li>
        <li><a href="#jam">Jam</a></li>
      </ul>
    </li>
    <li><a href="#controls">Controls</a></li>
    <li><a href="#getting-started">Getting started</a></li>
    <li><a href="#how-it-works">How it works</a></li>
    <li><a href="#license">License</a></li>
    <li><a href="#acknowledgments">Acknowledgments</a></li>
  </ol>
</details>

<div align="center">
  <a href="https://www.youtube.com/shorts/vbCkCsyrfgI"><img src="docs/trailer.jpg" alt="Watch the Dab FX launch video on YouTube: the game running on an Arduboy FX, the dancer dabbing in front of the moon, and the words OR JUST JAM" width="640"></a>
  <br>
  <a href="https://www.youtube.com/shorts/vbCkCsyrfgI"><strong>Watch the launch video »</strong></a>
</div>

## About the game

Dab FX is a pocket rhythm game for the [Arduboy FX][arduboy-url] family. A
dancer waits on a rooftop, arrows slide in from the right, and every one you
catch in the box lands a dab. A round is 59 notes and about half a minute. A
perfect one scores 5,900.

<div align="center">
  <img src="docs/title.gif" alt="The title screen: the dancer dabs in front of the moon beside the logo, with A for PLAY and B for JAM" width="384">
</div>

### Features

- **Two buttons to learn.** Left and Right, on the beat. That is the whole
  game.
- **Smooth animation.** 1,860 full-screen frames, drawn by code from one
  jointed dancer, streamed from the FX chip at 60 frames a second.
- **Real sampled music.** A 16-second loop at 12 kHz, and the music is the
  clock, so the notes stay on the beat.
- **Five dabs**, each to the left and the right, with a camera that punches in.
- **A freestyle mode** with live dabs, half speed and frame-by-frame stepping.
- **For every FX board**: a build for the Arduboy FX and one for the FX-C and
  Mini.

### Built with

[![C++][cpp-shield]][cpp-url] [![Arduino][arduino-shield]][arduino-url] [![AVR][avr-shield]][avr-url] [![Python][python-shield]][python-url]

The [Arduboy2][arduboy2-url] library, Python, NumPy, SciPy and Pillow for the
art and data, and the [Ardens][ardens-url] emulator for testing.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## The modes

### Play

<table>
  <tr>
    <td width="50%" valign="top" align="center">
      <img src="docs/play.gif" alt="A round in progress: arrows reach the box, the dancer dabs, and ACE! flashes as the score climbs" width="384">
    </td>
    <td width="50%" valign="top">
      After a four-beat count-in, tap the matching direction as each arrow
      reaches the box. The second half adds syncopation and doubles.<br><br>
      <strong>ACE!</strong> within 3 frames: 100 points<br>
      <strong>GOOD</strong> within 7 frames: 60 points<br>
      <strong>MISS</strong> too late, or the wrong way: your chain is gone<br><br>
      Hit all 59 for a <strong>FULL DAB!</strong>, or ace every one for
      <strong>PERFECT</strong>. The best score lasts until you switch off.
    </td>
  </tr>
</table>

### Jam

<table>
  <tr>
    <td width="50%" valign="top" align="center">
      <img src="docs/jam.gif" alt="The Jam show: the dancer runs through dabs in front of the moon while the camera zooms in and out" width="384">
    </td>
    <td width="50%" valign="top">
      No score, just the show: a looping 16-second performance you can join.<br><br>
      Tap Left or Right to throw in a dab of your own, A to drop to half
      speed, or Up to freeze it and step through the moves one frame at a
      time.
    </td>
  </tr>
</table>

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Controls

| Button | Title | Play | Jam |
|---|---|---|---|
| Left / Right | | Dab, on the beat | Dab; one frame back or forward while frozen |
| Up | | | Freeze, resume |
| Down | Sound on or off | Sound on or off | Sound on or off |
| A | Play | Play again, on the results | Half speed, normal speed |
| B | Jam | Back to the title | Back to the title |

The sound starts the way your Arduboy's own setting has it, and the game saves
nothing to the device.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Getting started

1. Download the file for your Arduboy from the
   [latest release](https://github.com/bateske/DabFX/releases/latest):

   | Your Arduboy | Download |
   |---|---|
   | **Arduboy FX** | [DabFX.arduboy](https://github.com/bateske/DabFX/releases/download/v1.0.0/DabFX.arduboy) |
   | **Arduboy FX-C** or **Arduboy Mini** | [DabFX-FXC-Mini.arduboy](https://github.com/bateske/DabFX/releases/download/v1.0.0/DabFX-FXC-Mini.arduboy) |

2. Connect the Arduboy over USB and open [Arduboy Web Tools][webtools-url] in
   Chrome or Edge.
3. Upload the file from the Sketch tab, or add it to your cart in the Cart
   Editor.

> [!NOTE]
> The FX selects its flash chip on a different pin from the FX-C and Mini, so
> they need different binaries. `DabFX.arduboy` holds both, for tools and
> sites that pick the one for your board. Some tools always take the first,
> which is the FX one; the second file holds only the FX-C and Mini binary. If
> the animation looks reduced and the music is only a beat, you have the wrong
> one, or the FX data was not written.

To build the game yourself, see [BUILDING.md](BUILDING.md).

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## How it works

Nothing on screen is drawn from sprites in the program. Every tick, the game
reads one finished 1,024-byte frame and one 200-sample block of music from the
FX flash chip, then draws the score, the notes and the lettering on top:

| At a glance | |
|---|---|
| Processor | ATmega32U4: 8-bit, 16 MHz |
| Screen | 128x64, 1-bit |
| Program | 26,586 B of flash |
| RAM | 1,617 B of 2,560 B, with a 1,024 B screen buffer |
| FX data | 2 MiB: 1,860 frames and 16 seconds of audio |
| Sound | 8-bit, 12 kHz, over PWM to the speaker |

The dancer is a jointed figure in [Python](src/dance.py): poses, timing curves
and clothing outlines, drawn at nine times the size and reduced to one bit per
pixel. If the FX data is missing, the game still plays, with a small animation
and a beat kept in the program itself. [BUILDING.md](BUILDING.md) explains the
rest.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## License

The code, documentation and art of Dab FX are under the MIT licence: see
[LICENSE](LICENSE). The bundled Arduboy2 library and Arduino core keep their
own terms, listed in [CREDITS.md](CREDITS.md).

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Acknowledgments

- The game was made with OpenAI Codex, and its beat was generated with OpenAI
  Sound, then edited and mastered for the Arduboy's speaker.
- [Arduboy2][arduboy2-url] by Scott Allen and its contributors.
- [Ardens][ardens-url] by Peter Brown, the emulator behind the screenshots and
  the gameplay GIFs.
- The [Arduboy community][community-url].

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- MARKDOWN LINKS & IMAGES -->
[release-shield]: https://img.shields.io/github/v/release/bateske/DabFX?style=for-the-badge&labelColor=0d0a1c&color=a6d900
[release-url]: https://github.com/bateske/DabFX/releases/latest
[stars-shield]: https://img.shields.io/github/stars/bateske/DabFX?style=for-the-badge&labelColor=0d0a1c&color=6246e0
[stars-url]: https://github.com/bateske/DabFX/stargazers
[forks-shield]: https://img.shields.io/github/forks/bateske/DabFX?style=for-the-badge&labelColor=0d0a1c&color=6246e0
[forks-url]: https://github.com/bateske/DabFX/network/members
[issues-shield]: https://img.shields.io/github/issues/bateske/DabFX?style=for-the-badge&labelColor=0d0a1c&color=6246e0
[issues-url]: https://github.com/bateske/DabFX/issues
[license-shield]: https://img.shields.io/badge/license-MIT-a689ff?style=for-the-badge&labelColor=0d0a1c
[license-url]: https://github.com/bateske/DabFX/blob/main/LICENSE
[platform-shield]: https://img.shields.io/badge/platform-Arduboy%20FX-26185c?style=for-the-badge&labelColor=0d0a1c
[boards-shield]: https://img.shields.io/badge/boards-FX%20%2B%20FX--C%20%2B%20Mini-26185c?style=for-the-badge&labelColor=0d0a1c
[flash-shield]: https://img.shields.io/badge/program-26%20KB-a6d900?style=for-the-badge&labelColor=0d0a1c
[data-shield]: https://img.shields.io/badge/FX%20data-2%20MiB-a6d900?style=for-the-badge&labelColor=0d0a1c
[ram-shield]: https://img.shields.io/badge/RAM-2.5%20KB-a6d900?style=for-the-badge&labelColor=0d0a1c
[arduboy-url]: https://www.arduboy.com
[community-url]: https://community.arduboy.com
[webtools-url]: https://bateske.github.io/Arduboy-Webtools/
[arduboy2-url]: https://github.com/MLXXXp/Arduboy2
[ardens-url]: https://github.com/tiberiusbrown/Ardens
[cpp-shield]: https://img.shields.io/badge/C++-00599C?style=for-the-badge&logo=cplusplus&logoColor=white
[cpp-url]: https://isocpp.org/
[arduino-shield]: https://img.shields.io/badge/Arduino-00878F?style=for-the-badge&logo=arduino&logoColor=white
[arduino-url]: https://www.arduino.cc/
[avr-shield]: https://img.shields.io/badge/ATmega32U4-283272?style=for-the-badge&logo=microchip&logoColor=white
[avr-url]: https://www.microchip.com/en-us/product/atmega32u4
[python-shield]: https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white
[python-url]: https://www.python.org/

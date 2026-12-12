# 03 · Core module (work in progress)

A case for a Raspberry Pi 3 (B or B+) in the same style as the [console](../01-console). It uses the same wedge with the same height, panel angle and front lip, but it is a bit wider and deeper, so it lines up with the ESP32 modules on a desk. It has the same 1.44" ST7735S screen as the console, driven from the Pi's GPIO.

The Pi is meant to be the base station for the other modules. It powers them over USB, talks to them over serial and runs the control panel all day.

<p align="center"><img src="case/renders/5_lineup.png" width="90%" alt="The core between two consoles"></p>

## Status

- The case is modeled in [`case/source/core_module.scad`](case/source/core_module.scad): shell, base and LCD retainer. The collision check is clean for the Pi, the LCD, the GPIO wires and the fan.
- The Pi dimensions come from the official mechanical drawing. Values tagged `[MEASURE]` in the source (port overhang, LED and SoC positions) still need checking with calipers on a real board.
- First test print: the Pi sat well on the base, but there was spare room on the sides. Version 2 is 5 mm narrower and moves the board against the right wall, so HDMI, power and audio sit about 1 mm behind the wall. All three parts are in [`case/core_case.3mf`](case/core_case.3mf), ready for Bambu Studio.

## Layout

| Side | What is there |
|---|---|
| Front panel | 1.44" LCD in the stepped bezel, a row of five buttons (decorative), ribs on both sides |
| Front lip | Hazard stripes, two lamps where the Pi's PWR and ACT LEDs shine through. The microSD card stays inside: take the base off to swap it |
| Right | Micro-USB power, HDMI and audio in raised frames, armor plate above |
| Back | One port bay for Ethernet and the four USB ports, exhaust slots above |
| Left | Low intake vents, armor plate above |
| Top | Round grille over an optional 30 mm fan, rails and bolts as on the console |
| Base | Pi standoffs, vent slots under the board |

The ports sit just inside the walls, so the shell is simply lowered over the board, with no slots or plugs.

<p align="center">
  <img src="case/renders/1_front.png" width="49%" alt="Front">
  <img src="case/renders/2_back.png" width="49%" alt="Back">
  <img src="case/renders/4_right.png" width="49%" alt="Right side">
  <img src="case/renders/3_cutaway.png" width="49%" alt="Cutaway with the Pi, LCD and fan">
</p>

## Controls version

Set `controls = true` for a version you can play with: a knob (a 16 mm B100K potentiometer) at the front right of the lid, a push button (12 × 12 tact switch with a round cap) at the back right, and a buzzer module behind the back wall. The fan stays between the knob and the button. The width and the front panel are the same as the plain version.

<p align="center">
  <img src="case/renders/6_controls_front.png" width="49%" alt="Controls version, front">
  <img src="case/renders/7_controls_back.png" width="49%" alt="Controls version, back, with the buzzer grille">
</p>

Nothing hangs from the lid, so the only supports are the tree supports under the lid:

- The pot goes through a hole in the lid and is held by its own M7 nut. The knob has a recess that hides the nut. Bend the pot's three pins down before you fit it.
- The switch sits in a printed carrier (`switch_carrier.stl`) under the lid, held by two M2 × 6 flat-head screws from the top. The legs come out through the side slots.
- The buzzer module rests in a ring on the back wall, with its pins pointing right, and a small bar (`buzzer_clamp.stl`) holds it in place with two M2 × 8 screws.

All the parts for this version are in [`case/core_case_controls.3mf`](case/core_case_controls.3mf). The base and the LCD retainer are the same as the plain version.

The Raspberry Pi has no analog inputs, so the pot needs an ADC. An ADS1115 module on I2C is the easiest option.

| Part | Pi header pin |
|---|---|
| Button | 11 (GPIO 17) and 9 (GND), with the internal pull-up |
| Buzzer S | 33 (GPIO 13, PWM) |
| Buzzer − / + | 34 (GND) / to be decided: pin 17 (3.3 V) is taken by the ADS1115, and pin 1 by the LCD |
| ADS1115 VDD / GND | 17 (3.3 V) / 20 (GND) |
| ADS1115 SDA / SCL | 3 (GPIO 2) / 5 (GPIO 3) |
| Pot | Ends to the ADS1115's 3.3 V and GND, middle pin to A0 |

The switch, cap, pot and buzzer sizes in the source are estimates tagged `[MEASURE]`, taken from a photo.

## Parts

| Part | Notes |
|---|---|
| `shell.stl` | Main case, 74 × 106 × 64 mm with the side plates and rails. Print standing on its open bottom edge. The flat lid prints as a long bridge and sags inside, so the 3MF turns on tree supports from the build plate for this part only. They reach the lid through the open bottom and break off from below. Two support blockers keep them out of the port windows and the back vents |
| `base.stl` | Bottom plate, 72 × 106 mm, with four M2.5 standoffs for the Pi |
| `retainer.stl` | Holds the LCD from behind (same part as the console) |

Hardware:

- 3 × M3 × 10 countersunk screws (base to shell). The back right corner holds the Ethernet jack, so the base rim keeps that corner in place
- 4 × M2.5 × 6 self-tapping screws (Pi to the standoffs)
- 2 × M2 × 6 screws (LCD retainer)
- A small heatsink for the SoC
- Optional: a 30 × 30 × 10 mm 5 V fan, with 4 × M3 × 16 screws and nuts through the lid

## Wiring

The LCD uses the Pi's SPI0. The fan takes 5 V straight from the header.

| LCD pin | Pi header pin |
|---|---|
| VCC | 1 (3.3 V) |
| GND | 6 (GND) |
| SCL | 23 (GPIO 11, SCLK) |
| SDA | 19 (GPIO 10, MOSI) |
| RES | 22 (GPIO 25) |
| DC / A0 | 18 (GPIO 24) |
| CS | 24 (GPIO 8, CE0) |
| BL | 12 (GPIO 18, PWM for brightness) or 17 (3.3 V) |

| Fan wire | Pi header pin |
|---|---|
| Red | 4 (5 V) |
| Black | 14 (GND) |

## Status screen

[`software/`](software) drives the LCD from Python (`spidev`, `lgpio`, Pillow; enable SPI with `dtparam=spi=on`). [`core_status.py`](software/core_status.py) shows the clock, each ESP32 board (online dot and signal, read from the panel's history database) and the Pi's IP, CPU temperature and Wi-Fi signal, every 5 seconds. It runs as the systemd service `core-display` from `~/core-display`. [`test_display.py`](software/test_display.py) draws a test card: `python3 test_display.py [0|180] [MHz]`.

## Export

For the controls version, add `-D controls=true` and also export `switch_carrier`, `knob` and `buzzer_clamp`.

```sh
openscad --backend=manifold -o case/stl/shell.stl -D 'part="shell"' case/source/core_module.scad
openscad --backend=manifold -o case/stl/base.stl -D 'part="base"' case/source/core_module.scad
openscad --backend=manifold -o case/stl/retainer.stl -D 'part="retainer"' case/source/core_module.scad
```

Check for collisions with `-D 'part="check"'`. An empty result means no part touches another. The Pi resting on its standoffs and the LCD in its frame show up as contact faces with no volume.

Set `fan = false` to drop the fan from the checks. The grille stays, since it also works as a passive vent.

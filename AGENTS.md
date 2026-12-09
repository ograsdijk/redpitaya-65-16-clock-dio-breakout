# Notes for agents working on this project

## Source of truth

* `scripts/` generates everything in `hardware/`:
  * `design.py`: parts, values, LCSC numbers, nets, hand-fit list and the JLC rotation
    and origin corrections (`design.JLC`).
  * `layout.py`: placement and the hand-routed, length-matched DIO routes, in Red Pitaya
    coordinates. `router.py` routes the rest.
  * `gen_footprints.py`, `symbols.py`, `gen_schematic.py`, `gen_pcb.py` write the KiCad files.
* `./build.ps1` regenerates the KiCad files, so edits made in the KiCad GUI are lost on the
  next build. Change the scripts instead.
* `REQUIREMENTS.md` is the dated decision log with sources; `README.md` describes the board
  as it is now.

## Tools

* KiCad 10 at `%LOCALAPPDATA%/Programs/KiCad/10.0/bin`. Run every script that imports
  `pcbnew` with KiCad's bundled `python.exe` (router.py needs its numpy).
* `tools/` is a copy of the needed parts of
  [pcb-tools](https://github.com/ograsdijk/pcb-tools) (`tools/README.md`), so this repo
  builds on its own.

## Rules

* Rev A is not ordered. Do not order anything; the user orders.
* The DIO BNCs connect straight to the Zynq (3.3 V LVCMOS, no buffer, no ESD protection).
  Never describe them as protected or 5 V tolerant.
* Keep every report self-contained: state the numbers being compared. Never present an
  estimate or an unverified value as verified.

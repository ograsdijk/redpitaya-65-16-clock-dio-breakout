# License scope

Copyright © 2026 Olivier Grasdijk.

- **Hardware, fab files and documentation:** the original hardware design, the
  generated design and fabrication files, and the project documentation are
  available under the
  [CERN Open Hardware Licence Version 2 – Permissive](LICENSES/CERN-OHL-P-2.0.txt).
- **Code:** the original build and generator code in `build.ps1`, `scripts/` and
  `tools/` is available under the [MIT License](LICENSES/MIT.txt).

## Third-party material

- **KiCad library footprints:** `scripts/gen_pcb.py` loads the standard parts
  (0603/0805 passives, MSOP-12, SOT-23-5, pin headers and sockets, JST PH) from the
  KiCad footprint library and the generated board embeds copies of them. The
  upstream library contributors retain copyright; those footprints are
  distributed under [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt) with the KiCad
  library exception.
  [Upstream library](https://gitlab.com/kicad/libraries/kicad-footprints) ·
  [KiCad library license and exception](https://www.kicad.org/libraries/license/)
  The BNC footprint in `hardware/RPBNC.pretty` is original, drawn from the SAMZO
  drawing by `scripts/gen_footprints.py`.
- **3D models:** the board references 3D models from the KiCad installation by
  path. Those models are not included in this repository.
- **Datasheets, schematics and manuals:** the files in `datasheets/` are copies of
  documents published by Red Pitaya, SpinCore Technologies, Texas Instruments and
  SAMZO, with plain-text extractions made from them for searching. They remain
  the property of those companies, are subject to their terms and are not covered
  by the licences above. They are included for reference only.

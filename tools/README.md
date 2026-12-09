# Vendored tools

Copies of the parts of [pcb-tools](https://github.com/ograsdijk/pcb-tools) this board's
build uses, taken from pcb-tools commit `674debd`, so the repository builds on its own.
`kicad/verify_fab_package.py` additionally records only the board's file name in the
release manifest, not the machine path. Fix bugs upstream first, then copy the file here.
See pcb-tools' `kicad/WORKFLOW.md` for the shared workflow.

- `kicad/`: `validate.ps1` (ERC, refilled DRC, parity), `export_board.py` (BOM, CPL,
  board geometry), `export_release.ps1` and `verify_fab_package.py` (Gerbers, drills,
  release manifest), `compare_board_geometry.py`.
- `jlcpcb/`: `audit_bom.py` and `jlc_search.py` (BOM coverage and live stock),
  `easyeda_pads.py` and `check_cpl.py` (JLC package models; this board uses its own
  `scripts/check_cpl.py`).

# Red Pitaya 65-16 TI Clock and DIO Breakout

A 4-layer daughter board that plugs onto the E1/E2 extension headers of a Red
Pitaya STEMlab 65-16 TI. It brings the external clock and DIO0_P..DIO5_P out to
a row of seven BNCs that hang beside the Red Pitaya, so the pair fits in a 1U
case.

```
10 MHz sine --J5--[49.9 term, 10 nF]--U1 LTC6957-2 --OUT1 LVDS--R5 100--> E2 23/24 (PCLK)
                                       FILTA/FILTB: JP1 shunts (ship H/H = 50 MHz BW)
                                       OUT2 shut down (SD2 high), supply U2 TPS7A2033 from E2 +5 V
E1 DIO0_P..DIO5_P --0 ohm R20-R25--> J6..J11 BNC   (direct to the Zynq, 3.3 V LVCMOS)
CLK_SEL (E2 21) -> J12: shunt fitted = external clock.   J13: 5 V fan.   J4: E2 pass-through (DNP)
```

**The DIO BNCs connect straight to the FPGA.** There is no buffer or protection.
Only drive them with 3.3 V logic: the absolute maximum is -0.4 to 3.85 V, and
there is no ESD protection on this board.

Front panel, left to right, viewed from the front: 10MHz, DIO5, DIO4, DIO3,
DIO2, DIO1, DIO0. This is the order the pins sit on the E1 header. The BNCs are
on a 17.78 mm pitch with M12 panel nuts.

The `scripts/` generators are the source of truth. `design.py` holds the parts,
LCSC numbers and nets; `layout.py` holds placement and the matched DIO routes in
Red Pitaya coordinates; `gen_pcb.py` builds the board. Run `./build.ps1` to
regenerate the KiCad files, check them and export a release. Edits made in the
KiCad GUI are overwritten by the next build. REQUIREMENTS.md records every
decision and its source.

## Ordering (JLCPCB, PCB + assembly)

- **PCB:** `fab/RedPitaya_65-16_Clock_DIO_Breakout_gerbers.zip`.
  - 118 x 88 mm, 4 layers, 1.6 mm. Choose the JLC04161H-7628 stackup: the 50
    ohm widths (0.36 mm) and the DIO delay matching assume it.
  - Any finish, 1 oz outer copper.
- **Assembly:** upload `fab/BOM_jlcpcb.csv` and `fab/CPL_jlcpcb.csv` (28
  placements).
  - **Top side:** all SMT parts, plus the JP1 2x3 header, the J12 1x2 header and
    the J13 JST PH fan connector.
  - **Bottom side:** the J1/J2 2x13 sockets (8.5 mm), so this is a two-sided
    through-hole assembly.
  - The CPL carries rotation and origin corrections taken from JLC's EasyEDA
    package models for U1, U2, J1, J2, J12, J13 and JP1 (see `design.JLC`).
    `scripts/check_cpl.py` checks them on every build.
  - Still check U1 pin 1, U2 and J13's latch side in JLC's placement preview.
- **Hand-fit:** `fab/hand_fit.csv` lists the seven BNCs, SAMZO
  BNC-KYWE-295-W4-N (LCSC C41416668).
  - They mount on the **bottom** side.
  - Bolt them to the front panel first, then solder, so they line up with the
    panel holes.
  - The board edge is 0.5 mm in front of the BNC bodies. Put a 0.5 mm shim or
    washer between each body and the panel.
- **Loose parts:** three 2.54 mm jumper shunts (LCSC C100114): two for JP1 and
  one for J12.
- **Stock:** JLC assembly stock on 2026-10-27 was 221 for the LTC6957IMS-2
  (C689886), the scarcest part. Check it again when you order.

## Before first power-up

1. **Stack height.**
   - The board sits on standard 8.5 mm sockets instead of Red Pitaya's tall
     ones, with M3 standoffs into the RP's four holes.
   - Measure how high the RP's E1/E2 shroud floor sits, then cut the standoffs
     to suit. Expect about 11-11.5 mm; it is not in the RP drawings.
   - Check that the heatsink clears the window.
2. **Shunts.**
   - JP1: both shunts on the "H" side (FILTA = FILTB = H, 50 MHz bandwidth,
     best for a 10 MHz sine).
   - J12: fit the shunt to select the external clock (it drives CLK_SEL).
3. **Termination.**
   - R5 terminates the LVDS pair at 100 ohm, the same as the DC1765A-B.
   - If the LMK03318's internal 100 ohm termination is enabled, remove R5.
4. **Supply budget.**
   - The LTC6957 draws about 30 mA from E2 +5 V through U2.
   - E2 +5 V is limited to <0.5 A, so a fan on J13 must stay well inside that.

## Checks that run on every build

- **ERC:** 0 errors, 0 warnings.
- **DRC:** zones refilled first; 0 violations, 0 unconnected items, schematic
  parity clean.
- **`scripts/check_design.py`:**
  - Header pins against the RP V1r3 pinout, and the LTC6957-2 / TPS7A20 pinning.
  - Exact pad sets of every signal net that leaves the board.
  - `layout.py` refuses a DIO route that comes within 0.6 mm of itself (a
    loop), which DRC cannot see because it is all one net.
  - DIO0..DIO5 measured from the copper: 74.8 mm each, all on the top layer,
    spread < 0.01 ps. That doesn't count the 0603 link body, which is the same
    on every channel.
  - LVDS pair U1 -> E2 at 13.44 mm on each side.
  - Socket pins on the RP header grid, the BNC row and edge, and the M3 holes.
  - Silkscreen at JLC's legend minimums: lines 0.15 mm, text 1.0 mm high with
    0.15 mm strokes, and at least 0.15 mm from every pad (KiCad's DRC checks none
    of these).
- **`scripts/check_cpl.py`:** every CPL position against the board, and the JLC
  rotation of each orientation-sensitive part.
- **`audit_bom.py`:** BOM/CPL/hand-fit coverage.
- **`verify_fab_package.py`:** Gerbers and drills against the 4-layer stack.

**Status:** rev A built and bench-tested; the test results are still to be written
up here.

- **Order:** 5 boards, JLCPCB order W2026102805343869, approved 2026-10-27, shipped
  2026-11-12. They were made from the files then named `RedPitaya_BNC_Breakout_RevA`,
  which match tag `rev-a-as-built` (commit 19834a4).
- **Since then:** commit bf8e69e brought the silkscreen to JLC's minimums and moved 13
  GND stitching vias out from under text. Pads, tracks, BOM and CPL are unchanged, but
  `fab/` on `main` no longer matches the boards you have. It is for the next order.

## Files

| Path | Contents |
|---|---|
| `hardware/` | Generated KiCad project |
| `scripts/` | Generators and checks |
| `fab/` | Gerbers, BOM/CPL, hand-fit list, ERC/DRC reports, audits, STEP |
| `docs/` | Schematic and PCB PDFs, renders, board geometry |
| `datasheets/` | Sources for the RP pinout and geometry, LMK03318, LTC6957 notes, TPS7A20, BNC, PulseBlaster |
| `tools/` | Copies of the shared [pcb-tools](https://github.com/ograsdijk/pcb-tools) this build uses |

KiCad 10 is required (10.0.8 used); set `KICAD_BIN` for a non-default install.
Licences: `LICENSE.md`.

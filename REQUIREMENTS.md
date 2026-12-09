# Red Pitaya BNC Breakout Rev A: requirements

This is the dated decision log from 2026-10-27, kept as written. It starts as a
requirements investigation; the later sections ("Decisions so far", "Status", "PCB
status") answer the open questions in section 7 and supersede the early SMA plans
(the board uses BNCs). README.md describes the board as built. The board was named
"Red Pitaya BNC Breakout Rev A" here; the repository is
redpitaya-65-16-clock-dio-breakout.

A daughter board that plugs onto the E1 and E2 extension headers of a Red Pitaya
**STEMlab 65-16 TI** and brings out:

- **E2 side:** the differential external ADC/PLL reference clock on two SMAs
  (CLK+ / CLK-), plus a way to set CLK_SEL.
- **E1 side:** a still-to-be-chosen subset of DIO0..DIO10 (P/N) on SMAs.

Sources (in `datasheets/`):
`Schematics_STEM_65-16_TI_V1r3_RevA.pdf` (Red Pitaya, released 14.10.2025; sheets
7, 8, 12, 14 are the ones used here) and `lmk03318.pdf` (TI SNAS669E). Text
extractions sit next to each PDF for grepping. Online:
<https://redpitaya.readthedocs.io/en/latest/developerGuide/hardware/GEN2/65-16_TI/top.html>.

## 1. Mechanical interface (from schematic sheet 12/14 vector drawing)

Origin = centre of the Red Pitaya mounting hole nearest the RF SMAs on the E1
edge; +X along the long edge towards Ethernet/USB, +Y towards E2. Values were
extracted from the vector PDF at its stated 2:1 scale; the hole pattern
reproduces the drawing's 84.0 x 54.0 mm dimensions exactly.

| Feature | Position (mm) | Notes |
|---|---|---|
| M3 holes (Ø3.0) | (0,0) (84,0) (0,54) (84,54) | 4 holes, use for standoffs |
| E1 (CN15) odd row (1,3..25) | Y = 2.870 | inner row; pin 1 at X = 38.815, pin 25 at X = 8.325 |
| E1 even row (2..26) | Y = 0.330 | outer row (board edge side) |
| E2 (CN11) odd row (1,3..25) | Y = 53.675 | outer row; pin 1 at X = 38.815, pin 25 at X = 8.325 |
| E2 even row (2..26) | Y = 51.135 | inner row |
| Header centre spacing E1 to E2 | 50.80 | exactly 20 x 2.54, X-aligned |
| RP PCB outline | 60.0 wide, holes 3.0 from long edges | 106.8 overall length incl. connectors |
| RP height | 17.9 overall | heatsink + Ethernet jack are the tallest parts |

**Cross-checked 2026-10-27** against Red Pitaya's STEMlab 125-14 3D model
(downloads.redpitaya.com/doc/3D_models/3D_STEM_125-14_v1.0.zip,
RedPitaya_3Dmodel.stp; the extension headers are common to the STEMlab boards).
The model's header holes and M3 holes, relative to the RF-end M3 hole, agree
with every table value to 0.005 mm:
- pin rows at Y 0.33 / 2.87 / 51.13 / 53.67
- pins at X 8.33..38.81
- M3 holes 84 x 54

So the E1 to E2 pin spacing is 50.80 mm (outer rows 53.34 mm). The user measured
59.28 mm across the shroud outer faces, which implies 8.48 mm wide shrouds. The
model does not show which end is pin 1; that comes from the 65-16 TI drawing.

Both headers are 2x13, 2.54 mm, **shrouded box headers** (Adam Tech BHR-26-VUA),
with the key and pin 1 at the same end (Ethernet end). Pin numbering is the same
orientation on both, so E1's odd row faces the board centre and E2's odd row faces
the board edge.

Heights above the RP PCB top surface, scaled from the sheet 14 side view
(17.9 mm reference): heatsink top ~11.7 mm (dimensioned), Ethernet jack
~11.4 mm, E1/E2 box-header shroud ~9.3 mm. A standard 8.5 mm female socket
seated on the header base would put our PCB at ~11.5 mm, i.e. into the
heatsink. A 16.13 mm elevated socket puts our PCB bottom at ~19 mm, ~7 mm
above the heatsink. Our board: all parts on the top side; edge-launch SMA
flanges (which hang ~2.5 mm below the PCB) must stay clear of the 9.3 mm
shrouds. Confirm ESW-113-33 insulator height and the box header's base
height from their drawings before fixing the standoff length.

On the 65-16 TI the heatsink spans almost the whole area between E1 and E2,
right up to the header shrouds (user, 2026-10-27; matches the sheet 14 3D
view). The heights above already come from the 65-16 TI drawing, so vertical
clearance is unchanged, but a solid board would cap the entire heatsink ~7 mm
above its fins. Board-shape options: (a) solid, rely on enclosure airflow;
(b) frame with a large window over the heatsink (keeps one rigid part, both
headers and all 4 standoffs); (c) two separate strips, one per header, each
on its own 2 standoffs (holes (0,0)/(84,0) for E1, (0,54)/(84,54) for E2).

**Chosen (user, 2026-10-27): (b) frame with window, plus fan mounting.**
Proposal (to confirm): heatsink spans roughly X 3..51 mm (side view, scaled
from the 84 mm hole pitch), centre about (27, 27). One 40 x 40 x 10 mm fan on
the top side, centred there, blowing down; Ø38 mm circular window under the
blades; 4 fan holes at 32 mm pitch: (11,11) (43,11) (11,43) (43,43), which
land on board material between the window and the socket rows. Extra vent
window(s) over the rest of the heatsink where the rails allow. Fan power: 5 V
from E2 pin 1 (RP limit 0.5 A; a 40 mm 5 V fan draws ~0.1 A) to a 2-pin
JST-style header. Stack height: our PCB bottom ~19 mm + 1.6 mm + 10 mm fan,
about 31 mm above the RP PCB. Check: S1/S2 USB-C (CN12/CN13) sit under the
E2 rail at the Ethernet end; cut out or accept they are covered.

Red Pitaya's mating requirement: an **elevated socket with insulator height
>= 16.13 mm (0.635")** to clear the heatsink and Ethernet jack. Their suggested
part is Samtec ESW-113-33-T-D. The socket must fit inside the box-header shroud.

Parts of the RP the daughter board would sit over or near (sheet 12):

- **S1/S2 (CN12, CN13)**: vertical USB-C serial-link ports on the top face, near
  E2 at the Ethernet end. Need a cutout or keep-out if they are used.
- **IN1/IN2 LV/HV jumpers**: on the top face next to the RF SMAs. Covered by a
  full-size board; need a cutout or accept removing the board to change range.
- JTAG header CN14 and user LEDs along the E1 edge at the Ethernet end; status
  LEDs; microSD on the short edge (side access, not affected).
- Passive heatsink over the Zynq: a full-width board above it reduces airflow.

## 2. E2 side: external clock

E2 pinout (sheet 8):

| Pin | Signal | Notes |
|---|---|---|
| 1 | +5 V | via 3 A polyfuse F1; RP doc limits draw to < 0.5 A |
| 2 | -5 V | < 100 mA |
| 21 | CLK_SEL | 49.9 ohm series into LMK03318 REFSEL; also to FPGA V17 via 49.9 ohm |
| 22, 25, 26, 12 | GND | |
| 23 | PCLK_P (Ext ADC CLK+) | goes to LMK03318 PRIREF_P |
| 24 | PCLK_N (Ext ADC CLK-) | goes to LMK03318 PRIREF_N |

Clock path on the RP (sheet 7): PCLK_P/N -> series AC-coupling caps -> LMK03318
PRIREF. Internal 125.000 MHz LVDS XO (SG3225VEN) feeds SECREF. LMK outputs:
DCLKIN 250 MHz, ADC_CLK 62.5 MHz, DAC/FPGA-DAC clock 125 MHz.

REFSEL has a 1 k to +1V8D / 1 k to GND divider (mid level by default).
Pull CLK_SEL to GND to select the external clock; leave it open or high for the
internal XO. LMK 3-level thresholds: VIL <= 0.4 V, VIM ~0.9 V, VIH >= 1.4 V.

Input requirements (LMK03318 datasheet sec. 8.9, matches RP docs):

| Parameter | Value |
|---|---|
| Frequency | 1 to 300 MHz; RP default config expects **125 MHz** |
| Differential swing | 0.2 to 2.0 V p-p (differential) |
| Common mode | 0.1 to 2.0 V (irrelevant, AC-coupled on the RP) |
| Slew rate (20-80 %) | **>= 0.5 V/ns**, differential or single-ended with N to GND |
| Duty cycle | 40 to 60 % |
| Standards | LVDS, LVPECL, CML, HCSL, LVCMOS |
| Termination | LMK internal; DIFFTERM_PRI = 1 (100 ohm P-N) is the reset default, but the RP's programmed config is unknown |

Consequences for this board:

- The slew-rate limit rules out a weak sine. A sine needs roughly
  Vpp >= 0.5 V/ns / (pi x f): about 1.3 V p-p at 125 MHz, about 16 V p-p at
  10 MHz (impossible). Low-frequency references must be square/LVDS/LVPECL.
- Any frequency other than 125 MHz needs the LMK03318 reprogrammed over I2C
  (address 0x50) and an FPGA reset; changing frequency live is not supported.
- With no valid external clock, OS >= 2.07-48 boots the PS from an internal
  33 MHz oscillator but the FPGA does nothing; older OS versions do not boot.
- The path SMA -> our board -> elevated socket (~16 mm) -> RP header is not
  impedance controlled. Acceptable up to 300 MHz if kept short and as a
  coupled pair; route our side as a 100 ohm differential pair.

## 3. E1 side: DIO

E1 pinout (sheet 8; FPGA balls from RP docs):

| Pins | Signal | FPGA | Notes |
|---|---|---|---|
| 1, 2 | +3V3 | | RP doc limits draw to < 0.5 A |
| 3 / 4 | DIO0_P / DIO0_N | G17 / G18 | default: external trigger in / trigger out |
| 5 / 6 | DIO1_P / DIO1_N | H16 / H17 | |
| 7 / 8 | DIO2_P / DIO2_N | J18 / H18 | |
| 9 / 10 | DIO3_P / DIO3_N | K17 / K18 | |
| 11 / 12 | DIO4_P / DIO4_N | L14 / L15 | |
| 13 / 14 | DIO5_P / DIO5_N | L16 / L17 | |
| 15 / 16 | DIO6_P / DIO6_N | K16 / J16 | CAN1 RX / TX option |
| 17 / 18 | DIO7_P / DIO7_N | M14 / M15 | CAN0 RX / TX option |
| 19 / 20 | DIO8_P / DIO8_N | Y9 / Y8 | |
| 21 / 22 | DIO9_P / DIO9_N | Y12 / Y13 | |
| 23 / 24 | DIO10_P / DIO10_N | Y7 / Y6 | |
| 25, 26 | GND | | |

Electrical limits: LVCMOS33, < 8 mA drive, absolute -0.40 to 3.85 V. DIO0-7
are on bank 35, DIO8-10 on bank 34; the pairs are true differential-capable
pairs (11 pairs or 22 single-ended).

Consequences for this board:

- **Direct FPGA pins cannot drive 50 ohm.** At 8 mA a 50 ohm-terminated cable
  sees about 0.4 V. Outputs to SMA need a buffer (for example a 5 V-powered
  74ACT/AHCT-style driver with series back-termination, or a 3.3 V 24 mA LVC
  part if ~1.5 V into 50 ohm is enough).
- **Inputs need protection.** SMA cables can deliver 5 V TTL or worse; the FPGA
  limit is 3.85 V. Use a 5 V-tolerant 3.3 V buffer (LVC family) or a series
  resistor + clamp, plus ESD protection at the connector. Decide on optional
  50 ohm input termination per channel.
- Buffers fix direction per channel in hardware, so the channel list and
  direction must be decided before the schematic (open question 1).
- Power available from the headers: +3V3 (E1), +5 V and -5 V (E2). Enough for a
  handful of logic buffers; not for many 50 ohm loads at 5 V (each ~50 mA
  high-level).

## 4. Project conventions to follow

Follow the existing generated-board pattern (e.g. `SynthHD_Ref_Shifter_RevA`):
`scripts/` (design.py, gen_footprints/gen_schematic/gen_pcb, check_design) as
source of truth, `build.ps1` driving KiCad 10 headless, shared tools (now copied into `tools/`)
(kicad validate/export_release, jlcpcb jlc_search/audit_bom, datasheets),
`fab/` JLCPCB release, `docs/`, DESIGN_NOTES.md / BOM.md / TEST_PLAN.md.

## 5. Existing boards checked (2026-10-27)

- **Red Pitaya Click Shield**: closest match. Plugs onto E1/E2; U.FL CLK IN+/-
  to ADC CLK+/- through a ZL40213 LVDS fanout buffer (also CLK OUT+/- and an
  on-board 125 MHz osc), U.FL TRIG IN/OUT on DIO0_P/N, DIO10_P as REF CLK IN.
  DIO0-7 only on an 8-pin logic-analyzer header, and DIO1-7 are partly
  claimed by the mikroBUS sockets. Gen 2 table lists the 65-16 TI for clock
  sync, but the prose list omits it (inconsistent). No SMA, no buffered DIO.
  <https://redpitaya.readthedocs.io/en/latest/developerGuide/hardware/ext_modules/click_shield/click_shield.html>
- **Red Pitaya Sensor extension module**: Grove/Arduino headers, no RF connectors.
- No third-party E1/E2 to SMA/BNC breakout found.

## 6. Decisions so far (2026-10-27)

- Custom board (Click Shield rejected: U.FL only, no buffered DIO).
- E1 channels are **inputs only**, no outputs. Signals are 3.3 V logic,
  ~50 Hz repetition but very fast edges. Plan per channel: SMA -> 50 ohm
  termination option -> ESD clamp -> series R -> 5 V-tolerant 3.3 V buffer
  (SN74LVC1G17 class, powered from E1 +3V3) -> DIO. Power from E1 +3V3 only.
- **Clock: on-board LTC6957-2, copying ADI demo board DC1765A-B** (user,
  2026-10-27; replaces the external DC1765A-B and the two clock SMAs).
  Sources: DC1765A demo manual rev F (dc1765af.pdf, BOM p4, schematic p5) and
  LTC6957 datasheet rev B (6957fb.pdf), both at analog.com; read in-browser,
  not saved locally (analog.com blocks scripted downloads).
  - 10 MHz sine in on one BNC -> R7 49.9 ohm to GND -> C6 10 nF -> IN+ (pin 3).
    IN- (pin 4) -> C8 10 nF -> R15 49.9 ohm to GND (demo board with J2 unused).
    Keep DNP footprints R6/R11/R14 as on the demo board.
  - Input level: 0.2-2 V p-p single-ended at the pin; datasheet Fig. 3
    (50 ohm single-ended source) handles up to +10 dBm sine.
  - FILTA = H, FILTB = H -> 50 MHz input bandwidth (datasheet Table 1, best for
    slow-slewing <100 MHz sine). Must stay user-configurable (user,
    2026-10-27): 3-pin H/L headers with shunts per pin, as the demo board's
    JP1/JP2 (330k defaults, R16-R19, keep a defined level with the shunt
    removed); shipped H/H. Same treatment for SD2 if OUT2 is kept.
  - SD1 = L (OUT1 on). OUT1+/- -> Z1/Z2 0 ohm -> R20 100 ohm across the pair
    (fitted, same as the demo board / current working setup; DNP-able if the
    LMK internal 100 ohm is confirmed on) -> short 100 ohm diff pair -> E2
    pins 23/24. **OUT2 shut down** (user, 2026-10-27): SD2 tied to V+
    through a resistor (0 ohm/DNP pair so it can be re-enabled), no SD2
    header, no monitor connector; OUT2+/- left open with a DNP 100 ohm (R21)
    footprint and short stubs for rework. Supply then ~26 mA typ / 30 mA max.
  - Supply 3.15-3.45 V, 38 mA typ / 45 mA max both outputs (26/30 mA one
    output). Low-noise 3.3 V LDO from E2 +5 V (not the RP's digital +3V3).
    Decoupling per demo board: 22 uF (ceramic instead of tantalum), 1 uF,
    0.1 uF, 10 nF at pin 2.
  - Layout: follow the demo manual's top-layer example; IC adjacent to E2.
- (superseded) Clock SMAs driven by an external converter (10 MHz sine in,
  DC1765A-B, differential clock out). Clock selection and LMK03318 setup are handled by the user. Board
  passes the pair through as a 100 ohm diff pair; add a DNP 100 ohm P-N
  footprint near the header in case the LMK internal termination is off.
- Input source is a SpinCore PulseBlasterESR-PRO (manual in `datasheets/`):
  3.3 V LVTTL "unterminated", 25 mA per bit, outputs "impedance matched to
  50 ohm", but the manual is ambiguous: it also says 25 mA is enough for a
  132 ohm load, and tells users to add a 50 ohm terminator at a high-Z scope.
  Source impedance is therefore **unconfirmed** (series 50 ohm vs low-Z driver).
  Check on the bench: open-circuit vs 50 ohm-loaded amplitude (~half = 50 ohm
  source). Design must work either way: per-channel 50 ohm termination
  selectable by solder jumper (default open), and a buffer with TTL-style
  thresholds (VIH ~1.35 V, e.g. SN74LV1T34 class, to be verified) so ~1.65 V
  into 50 ohm still switches cleanly.
- Channel-to-channel delay matters somewhat: length-match the SMA-to-buffer
  and buffer-to-header traces per channel; use one buffer part per channel
  from the same reel.
- DIO channel list (user's FPGA design, 2026-10-27); break out DIO0_P..DIO5_P
  (6 SMAs) for expansion:

  | Header | Ball | Dir | Function |
  |---|---|---|---|
  | DIO0_P | G17 | in | frequency-hop sign (low = base - hop, high = base + hop) |
  | DIO1_P | H16 | in | large phase-hop sign |
  | DIO2_P | J18 | in | small phase-hop sign |
  | DIO3_P | K17 | in | rising-edge external trace trigger |
  | DIO4_P | L14 | spare | unused today |
  | DIO5_P | L16 | **out** | optional periodic trace scheduler pulse, 1 us active high |

  DIO5_P is an **output**, which overrides the earlier "inputs only" answer.

  **Superseded (user, 2026-10-27): no buffers.** Each DIO0_P..DIO5_P goes
  straight from the E1 pin to its SMA centre pin, SMA shell to GND, as a 50 ohm
  trace, with a 0 ohm 0603 series resistor per DIO channel (fitted by default)
  so a series R can be swapped in later without a respin. Only 3.3 V-or-less sources may be connected (FPGA abs max 3.85 V,
  no ESD or overvoltage protection on this board). Direction is set purely
  in the FPGA design. The buffer/termination notes below are kept for
  history only.

  Termination rule (user, 2026-10-27): cables may be 50 ohm, but **every far
  end is high-Z**, in and out. So: outputs are series back-terminated (driver
  Rout + series R ~= 50 ohm, e.g. 33-39 ohm with an LVC driver), run from
  +3V3, and deliver full 3.3 V at the high-Z far end; no 5 V driver needed.
  Inputs are high-Z by default (relies on the source being back-terminated);
  the per-channel 50 ohm solder jumper stays as a fallback for ringing.
  Plan: every channel gets both an input-buffer and an output-driver
  footprint, and the assembly picks one, so direction can change later
  without a respin. DIO0_N..DIO5_N stay unconnected (or go to GND for return
  current; to decide).
- SMAs are edge-launch, pointing outward along the long edges.
- Board goes in an enclosure that isn't designed yet; board shape/cutouts TBD.

- More decisions (user, 2026-10-27): cut out over S1/S2 (CN12/CN13);
  spare-DIO header and E2 analog/serial header footprints, unpopulated by
  default; the PCB layout fixes the BNC positions and the enclosure is
  designed afterwards around it; **target total height 1U** (44.45 mm outer,
  roughly 40 mm inside a typical 1U case).
- Height budget conflict (estimates from sheet 14; RP PCB top ~6.5 mm above
  its feet): with RP's 16.13 mm elevated sockets our PCB top is ~27 mm up,
  right-angle BNC tops ~43 mm and fan tops ~37 mm + intake gap, which does
  not fit 1U. Proposed fix: standard-height 2x13 sockets (~8.5 mm, PCB bottom
  ~11.5 mm above RP PCB) with the board cut away over the heatsink and the
  Ethernet jack (U/frame shape), BNC row on a strip that overhangs beyond the
  RP's E1 long edge, fan on ~5 mm spacers over the window. Estimated BNC top
  ~36 mm, fan top ~35 mm above the case floor. Needs exact header base
  height, socket height, heatsink outline, JTAG header height and BNC
  drawing before committing.

- **BNC placement (user, 2026-10-27):** PCB extends past the RP's E1 long
  edge; the 7 right-angle BNCs mount on the **bottom side** of that overhang,
  hanging down beside the RP, barrels pointing away from it. Est. (typical
  right-angle PCB BNC ~14.5 mm tall, centreline ~7 mm below our PCB):
  with standard sockets, our PCB bottom ~18 mm above the case floor, BNC
  centres ~11 mm, BNC bottoms ~3.5 mm. Height is then set by the fan
  (~35 mm incl. 5 mm spacers), inside 1U. With RP's tall sockets the fan alone
  reaches ~42 mm + intake, so the lower stack is still needed.
  Bottom-side THT BNCs: check JLC assembly or hand-fit. Pass-through headers:
  2x13 footprints mirroring E1 and E2 1:1 (unpopulated), except E2 pins 23/24
  (clock pair, no stubs). Routing: 10 MHz sine runs as a 50 ohm trace from
  its BNC across to the LTC6957 next to E2; LVDS pair stays short.

## PCB status 2026-10-27 (later)

4-layer PCB generated by scripts/gen_pcb.py (placement in scripts/layout.py,
grid router scripts/router.py from pulse_gate_8ch_1u): 118.1 x 87.6 mm C-frame,
ERC 0, DRC 0 violations / 0 unconnected / 0 parity (refilled zones). Renders
in docs/img. Changes made during layout:
- E1 pass-through dropped (no room to fan out between the E1 socket and the
  heatsink); E2 pass-through J4 sits directly above J2 with parallel lanes.
- FILTA/FILTB on one 2x3 header JP1 (rows 1-3-5 FILTA, 2-4-6 FILTB; H column
  1-2, L column 5-6). R6 (OUT2 term) and R8 (SD2 low option) dropped; C6 (extra
  10 nF) dropped, demo-board decoupling kept (100 nF, 1 uF, 22 uF).
- RP standoff holes are plain NPTH M3. Board edge 0.5 mm in front of the BNC
  bodies (front shell pads need 0.3 mm to the edge): shim the panel 0.5 mm.
- **BNC order (user, 2026-10-27): E1 header order.** From the front, left to
  right: 10MHz, DIO5, DIO4, DIO3, DIO2, DIO1, DIO0, matching the pins as they
  sit on E1 seen from the panel side (DIO0 = pin 3, next to pin 1, on the
  right). Superseded the earlier 10MHz, DIO0..DIO5 reading order.
- **Traces matched (user, 2026-10-27).** DIO0..DIO5 are hand-routed in
  layout.py and length-matched E1 pin -> BNC centre pin at 74.8 mm each
  (about 460 ps). In header order the routes do not cross, so all six are on
  F.Cu over the solid In1 GND, with no vias: nested lanes in the band between
  the E1 pads and the BNC shell tops, then a serpentine (leg pitch >= 1.0 mm)
  in the gap left of each BNC, running into the centre pin along its axis.
  DIO0 (farthest BNC) has no serpentine and sets the target. DIO0 and DIO5
  step down a lane to clear the H2/H1 standoff holes. With one layer,
  matching is plain length matching. The 0 ohm links sit on the last segment
  into each BNC. The LVDS pair is length-matched U1 pin -> E2 pin at
  13.44 mm each (bump on CLK_P).
Release (2026-10-27): build.ps1 regenerates everything and runs ERC, refilled
DRC, check_design.py, the BOM/CPL export with EasyEDA rotation/origin
corrections (design.JLC, asserted by check_cpl.py), the coverage audit and the
verified 4-layer Gerber package. The BNCs are hand-fit through the panel; the
unused E1 pins are explicit no-connects. See README.md for ordering.
Not done yet: stack-height check against the real socket (shroud floor height
unknown); nothing ordered or built.

## Status 2026-10-27

Schematic generated from `scripts/` (design.py, symbols.py, gen_schematic.py,
gen_footprints.py): ERC 0 errors / 0 warnings, PDF in docs/. Parts chosen
(LCSC): LTC6957IMS-2#TRPBF C689886 (221 in stock), TPS7A2033PDBVR C2862740,
SAMZO BNC-KYWE-295-W4-N C41416668 (right-angle, M12 panel nut, axis 7.0 mm
from PCB, body 10x10x12.2 mm), 8.5 mm 2x13 socket C64320, PH 2-pin C131337,
2.54 mm headers. PCB not started.

RP 65-16 TI geometry, extracted from the 1:1 vector side and end views on
schematic sheet 14 (heights above the RP PCB top; X/Y in RP coords, origin =
M3 hole at the RF-SMA end of the E1 edge; PCB top at y=129.76 in the side view,
feet 84.0 mm apart and 54.0 mm apart confirm scale and origin):

| Part | X | Y | Height |
|---|---|---|---|
| Heatsink (tallest, user confirms) | 3.9 .. 59.1 | 6.5 .. 47.5 | 11.72 |
| Ethernet jack | 65.1 .. 89.7 | 3.0 .. 20.8 | 11.35 |
| S1 / S2 USB-C (vertical) | 53.7..62.5 / 69.2..78.0 | 49.9 .. 54.5 | 10.5 |
| E1 / E2 box-header shroud | 3.3 .. 43.9 | -2.9..5.8 / 47.8..56.6 | 9.29 |
| JTAG header CN14 | 63.3 .. 78.6 | -0.5 .. 2.1 | 8.0 |
| Electrolytics (2) | 58.0 .. 64.6 | 3.1..9.9 / 13.3..19.9 | 7.7 |
| IN1/IN2 LV/HV jumpers | -0.1 .. 6.6 | 29.6..35.9 / 42.6..47.4 | 6.0 |
| RF SMAs (beyond RP edge) | < -3 | from 2.5 up | ~4.4 |

Everything under the frame rails is below the 9.29 mm shroud, so the inner
floor height of the shroud only sets the standoff length (expect ~11-11.5 mm;
confirm with the real socket), not any clearance.
- Board-mounted fan does not work with the low stack: with the board ~11 mm
  above the RP and the heatsink (11.7 mm) poking through the window, every
  40/50/60 mm fan hole pattern lands over the heatsink, on an RP standoff, or
  over the RP's own SMA cable area. **Decided (user, 2026-10-27): no screw
  holes; the fan is either glued onto the board or mounted to the case.** To
  allow gluing, reserve a 60 x 60 mm fan seat centred over the heatsink: a 60 mm
  fan spans both rails (a 40 mm fan would not reach either). Inside the seat,
  top side: no part taller than the socket solder tails (~3 mm), and bare
  silkscreen-marked glue strips on both rails. Fan on ~4 mm glue blocks puts
  its top ~33 mm above the case floor. J13 just outside the seat.
- J3 (E1 pass-through) should be an SMD 2x13 so nothing protrudes below the
  E1 rail (THT tails would hit the E1 shroud / JTAG header); J4 stays THT on
  the E2 overhang beyond the RP edge.
- Planned frame (RP coords): E1/BNC strip X -14..104, Y -13.5..5.3 (BNC body
  front face = board edge = panel at Y -13.5, pitch 17.78 mm, clock BNC at the
  left end); bridge X -3..2.5 over the LV/HV jumpers; E2 rail X -3..52,
  Y 48.9..~63 (overhang beyond RP edge for U1, U2, JP1/JP2, J12, J13, J4);
  cutouts for heatsink, Ethernet jack and S1/S2.

## 7. Open questions (need answers before schematic)

1. **E1 channels:** which DIOs go to SMA, and for each: input, output, or
   bidirectional (unbuffered)? Required output level into 50 ohm / Hi-Z?
   Required input levels (TTL 5 V? 3.3 V? NIM?) and termination (50 ohm or Hi-Z)?
   Any speed requirement (edge rate / max toggle frequency)?
2. **Clock source:** what drives the clock SMAs (LVDS/LVPECL from a
   distribution board, a single-ended square, a sine from a synthesiser)?
   Frequency (125 MHz or other)? If single-ended, add an on-board balun or
   single-ended mode (50 ohm to GND on P, N AC-grounded) as an option.
3. CLK_SEL: user wants it **exposed** (2026-10-27, revises the earlier
   "not touched"). Proposal: 3-pin header CLK_SEL / GND / spare, jumper to
   GND = external clock, open = RP default. Note REFSEL is tri-level and the
   RP board also ties CLK_SEL to FPGA ball V17 through 49.9 ohm.
4. **Board shape:** one board spanning both headers (covers heatsink, LV/HV
   jumpers, S1/S2), or a frame/two small boards? Do S1/S2 or the LV/HV jumpers
   need to stay accessible?
5. **SMA type:** edge-launch along the two long edges (outward), or vertical?
   How many per edge (edge length allows ~8-10 at wrench pitch)?
6. **Enclosure:** bare board on standoffs, or inside a case/panel that fixes
   connector positions?
7. Assembly: JLCPCB full assembly as with the other boards (SMAs and elevated
   sockets as THT lines), or hand-fit sockets?

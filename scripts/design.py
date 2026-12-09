"""Single source of truth for the Red Pitaya 65-16 Clock and DIO Breakout, rev A.

Daughter board for a Red Pitaya STEMlab 65-16 TI, mated to its E1 and E2 2x13
IDC headers from above. Provides:

  * 10 MHz sine in (BNC) -> LTC6957-2 (copy of ADI demo board DC1765A-B) ->
    LVDS into E2 pins 23/24 (Ext ADC CLK+/-), the LMK03318 PRIREF input.
  * DIO0_P..DIO5_P from E1 straight to six BNCs through 0 ohm links.
  * CLK_SEL (E2 pin 21) on a jumper header; jumper to GND = external clock.
  * 5 V fan connector; an unpopulated pass-through footprint for every other
    E2 pin (the clock pair stays stub-free). E1 has none: its strip between the
    socket and the heatsink is too narrow to fan out the remaining E1 pins.

Requirements and their sources: ../REQUIREMENTS.md. Every LCSC number was
returned by tools/jlcpcb/jlc_search.py on STOCK_DATE.
"""
PROJECT = "RedPitaya_65-16_Clock_DIO_Breakout"
TITLE = "Red Pitaya STEMlab 65-16 TI Clock and DIO Breakout"
REV = "A"
DATE = "2026-10-27"
SILK_DATE = "2026-12"   # date printed with the revision on the silkscreen
STOCK_DATE = DATE

# key: (MPN, LCSC, JLC class)
P = {
    "R0": ("0603WAF0000T5E", "C21189", "Basic"),
    "R49R9": ("0603WAF499JT5E", "C23185", "Basic"),
    "R100": ("0603WAF1000T5E", "C22775", "Basic"),
    "R330K": ("0603WAF3303T5E", "C23137", "Basic"),
    "C10N": ("CL10B103KB8NNNC", "C1589", "Extended"),
    "C100N": ("CC0603KRX7R9BB104", "C14663", "Basic"),
    "C1U": ("CL10A105KB8NNNC", "C15849", "Basic"),
    "C22U": ("CL21A226MAQNNNE", "C45783", "Basic"),
    "LTC6957": ("LTC6957IMS-2#TRPBF", "C689886", "Extended"),
    "TPS7A20": ("TPS7A2033PDBVR", "C2862740", "Extended"),
    "BNC": ("BNC-KYWE-295-W4-N", "C41416668", "Extended"),
    "SOCK": ("2.54-2*13PFemale", "C64320", "Extended"),
    "HDR6": ("2.54-2*3PPin", "C65114", "Extended"),
    "HDR2": ("PZ254V-11-02P", "C492401", "Extended"),
    "PH2": ("B2B-PH-K-S(LF)(SN)", "C131337", "Extended"),
    "DNP": ("", "", "DNP"),
}
STOCK = {"C21189": 21732438, "C23185": 1614183, "C22775": 10288829, "C23137": 917823,
         "C1589": 2127727, "C14663": 41574240, "C15849": 13086818, "C45783": 4052320,
         "C689886": 221, "C2862740": 146397, "C41416668": 750, "C64320": 5705,
         "C65114": 43731, "C492401": 931346, "C131337": 197942}
# Jumper shunts for JP1 (two) and J12 (one), 2.54 mm closed top: C100114, fitted by hand.

# JLC/EasyEDA package model vs. the KiCad footprint, from the EasyEDA component
# data (easyeda.com/api/products/<LCSC>/components, read 2026-10-27; pads compared
# by scratch script). JLC rotation = KiCad rotation + "rot" (CCW from above).
# "origin": "centroid" puts the CPL point on the pad centroid (EasyEDA's origin for
# these connectors); KiCad's is pin 1. Parts not listed match KiCad (0603/0805
# within 0.15 mm, no turn).
#   C689886 MSOP-12: EasyEDA pin 1 bottom-left (pins along X), KiCad top-left (along Y).
#   C2862740 SOT-23-5: EasyEDA pins 1-3 on +X, KiCad on -X.
#   C65114 2x3 / C492401 1x2 header: EasyEDA rows along X, KiCad along Y.
#   C64320 2x13 socket: rows along X in EasyEDA; its numbering is mirrored against
#     KiCad's socket, which does not matter for an unpolarised socket (grid matches).
#   C131337 JST PH: EasyEDA pin 1 at +X, KiCad at -X (origin on pin 1).
JLC = {"C689886": {"rot": 270.0, "origin": None},
       "C2862740": {"rot": 180.0, "origin": None},
       "C65114": {"rot": 270.0, "origin": "centroid"},
       "C492401": {"rot": 270.0, "origin": "centroid"},
       "C64320": {"rot": 270.0, "origin": "centroid"},
       "C131337": {"rot": 180.0, "origin": "centroid"}}
# Hand-fit: the BNCs, soldered with the front panel bolted on so they line up with
# its holes (their barrel direction also has no check in JLC's model: the EasyEDA
# pad numbering does not match the footprint).
HAND_FIT = ["J5", "J6", "J7", "J8", "J9", "J10", "J11"]

R = "Resistor_SMD:R_0603_1608Metric"
C = "Capacitor_SMD:C_0603_1608Metric"
C08 = "Capacitor_SMD:C_0805_2012Metric"
MSOP12 = "Package_SO:MSOP-12_3x4.039mm_P0.65mm"
SOT235 = "Package_TO_SOT_SMD:SOT-23-5"
BNC = "RPBNC:BNC_SAMZO_BNC-KYWE-295-W4-N_Horizontal"
SOCK = "Connector_PinSocket_2.54mm:PinSocket_2x13_P2.54mm_Vertical"
HDR26 = "Connector_PinHeader_2.54mm:PinHeader_2x13_P2.54mm_Vertical"
HDR6 = "Connector_PinHeader_2.54mm:PinHeader_2x03_P2.54mm_Vertical"
HDR2 = "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical"
PH2 = "Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical"
MH = "MountingHole:MountingHole_3.2mm_M3"

# Red Pitaya extension header pinout (65-16 TI schematic V1r3, sheet 8).
E1_NETS = {"1": "+3V3", "2": "+3V3", "25": "GND", "26": "GND"}
for i in range(6):
    E1_NETS[str(3 + 2 * i)] = f"DIO{i}_P"
# DIO0_N..DIO5_N and DIO6..DIO10 P/N are not used (the E1 pass-through was dropped:
# no room to fan it out beside the heatsink); they are no-connects on J1.
E1_UNUSED = [str(n) for n in range(3, 25) if str(n) not in E1_NETS]
E2_NETS = {"1": "+5V", "2": "-5V", "3": "SPI_MOSI", "4": "SPI_MISO", "5": "SPI_SCK",
           "6": "SPI_CS", "7": "UART_TX", "8": "UART_RX", "9": "I2C_SCL", "10": "I2C_SDA",
           "11": "AIN_CM", "12": "GND", "13": "AI0", "14": "AI1", "15": "AI2", "16": "AI3",
           "17": "AO0", "18": "AO1", "19": "AO2", "20": "AO3", "21": "CLK_SEL", "22": "GND",
           "23": "CLK_P", "24": "CLK_N", "25": "GND", "26": "GND"}
# The pass-through copy of E2 leaves out the clock pair so it carries no stubs.
E2_PASS = {k: v for k, v in E2_NETS.items() if k not in ("23", "24")}

DIO_BNC = range(6)  # DIO0_P..DIO5_P go to BNCs


def X(ref, sym, val, fp, part, nets, desc="", pcb=None):
    m, l, j = P[part]
    return dict(ref=ref, sym=sym, value=val, fp=fp, mpn=m, lcsc=l, cls=j, nets=nets,
                pcb=pcb, dnp=(part == "DNP" and sym != "MountingHole"), desc=desc)


COMPONENTS = []


def add(*a, **k):
    COMPONENTS.append(X(*a, **k))


# ---- Red Pitaya headers ------------------------------------------------------
add("J1", "Conn_02x13", "E1", SOCK, "SOCK", E1_NETS,
    "Mates RP E1 (DIO). 8.5 mm 2x13 socket on the bottom side")
add("J2", "Conn_02x13", "E2", SOCK, "SOCK", E2_NETS,
    "Mates RP E2 (power, analog, serial, CLK). 8.5 mm 2x13 socket on the bottom side")
add("J4", "Conn_02x13", "E2 pass-through", HDR26, "DNP", E2_PASS,
    "Unpopulated 1:1 copy of E2; pins 23/24 not connected (clock pair stays stub-free)")

# ---- DIO to BNC --------------------------------------------------------------
for i in DIO_BNC:
    add(f"R{20 + i}", "R", "0", R, "R0", {"1": f"DIO{i}_P", "2": f"DIO{i}_BNC"},
        f"DIO{i}_P series link; swap for a series R or lift to disconnect")
    add(f"J{6 + i}", "Conn_Coax", f"DIO{i}", BNC, "BNC", {"1": f"DIO{i}_BNC", "2": "GND"},
        f"DIO{i}_P BNC. Direct to the FPGA: 3.3 V LVCMOS, abs max -0.4 to 3.85 V")

# ---- 10 MHz input and LTC6957-2 (DC1765A-B copy) --------------------------------
add("J5", "Conn_Coax", "10MHz IN", BNC, "BNC", {"1": "REF_IN", "2": "GND"},
    "10 MHz sine reference in, 50 ohm. -10 to +10 dBm (0.2 to 2 Vpp)")
add("R1", "R", "49.9", R, "R49R9", {"1": "REF_IN", "2": "GND"},
    "50 ohm input termination (DC1765A R7)")
add("C1", "C", "10n", C, "C10N", {"1": "REF_IN", "2": "IN_P"},
    "Input AC coupling (DC1765A C6)")
add("C2", "C", "10n", C, "C10N", {"1": "IN_N", "2": "IN_N_T"},
    "IN- AC coupling (DC1765A C8)")
add("R2", "R", "49.9", R, "R49R9", {"1": "IN_N_T", "2": "GND"},
    "IN- matched 50 ohm to GND (DC1765A R15)")
add("U1", "LTC6957-2", "LTC6957-2", MSOP12, "LTC6957",
    {"1": "FILTA", "2": "+3V3C", "3": "IN_P", "4": "IN_N", "5": "GND", "6": "FILTB",
     "7": "SD2", "10": "OUT1_N", "11": "OUT1_P", "12": "GND"},
    "Sine to LVDS buffer. SD1 tied low (OUT1 on)")
add("R3", "R", "0", R, "R0", {"1": "OUT1_P", "2": "CLK_P"}, "DC1765A-B Z1")
add("R4", "R", "0", R, "R0", {"1": "OUT1_N", "2": "CLK_N"}, "DC1765A-B Z2")
add("R5", "R", "100", R, "R100", {"1": "CLK_P", "2": "CLK_N"},
    "LVDS termination (DC1765A-B R20). Remove if the LMK03318 100 ohm DIFFTERM is confirmed on")
add("R7", "R", "0", R, "R0", {"1": "SD2", "2": "+3V3C"}, "SD2 high: OUT2 shut down (lift and tie SD2 low to enable it)")
add("JP1", "Conn_02x03", "FILT", HDR6, "HDR6",
    {"1": "+3V3C", "3": "FILTA", "5": "GND", "2": "+3V3C", "4": "FILTB", "6": "GND"},
    "Row 1-3-5 FILTA, row 2-4-6 FILTB: shunt 1-3 / 2-4 = H, 3-5 / 4-6 = L. "
    "Ships H/H (50 MHz input bandwidth, for a 10 MHz sine)")
add("R9", "R", "330k", R, "R330K", {"1": "FILTA", "2": "GND"},
    "FILTA defined low with the shunt removed (DC1765A R16-R19)")
add("R10", "R", "330k", R, "R330K", {"1": "FILTB", "2": "GND"},
    "FILTB defined low with the shunt removed")
add("C3", "C", "22u", C08, "C22U", {"1": "+3V3C", "2": "GND"}, "Bulk (DC1765A C16, ceramic)")
add("C4", "C", "1u", C, "C1U", {"1": "+3V3C", "2": "GND"}, "DC1765A C14")
add("C5", "C", "100n", C, "C100N", {"1": "+3V3C", "2": "GND"}, "DC1765A C13, at U1 pin 2")

# ---- 3.3 V for the clock buffer ------------------------------------------------
add("U2", "TPS7A20", "TPS7A2033", SOT235, "TPS7A20",
    {"1": "+5V", "2": "GND", "3": "+5V", "5": "+3V3C"},
    "Low-noise 3.3 V LDO (10 uVrms) from E2 +5 V; U1 draws ~26 mA")
add("C7", "C", "1u", C, "C1U", {"1": "+5V", "2": "GND"}, "LDO input")
add("C8", "C", "1u", C, "C1U", {"1": "+3V3C", "2": "GND"}, "LDO output")

# ---- CLK_SEL and fan -----------------------------------------------------------
add("J12", "Conn_01x02", "CLK_SEL", HDR2, "HDR2", {"1": "CLK_SEL", "2": "GND"},
    "Jumper fitted = external clock (CLK_SEL low); open = RP internal XO")
add("J13", "Conn_01x02", "FAN 5V", PH2, "PH2", {"1": "+5V", "2": "GND"},
    "5 V fan from E2 +5 V (RP allows < 0.5 A total on E2 +5 V)")

# ---- mounting (RP M3 standoff holes) ----------------------------------------------
for i in range(1, 5):
    add(f"H{i}", "MountingHole", "M3", MH, "DNP", {}, "Red Pitaya M3 standoff (NPTH)")

NO_CONNECTS = ([("U2", "4"), ("J4", "23"), ("J4", "24"), ("U1", "8"), ("U1", "9")]  # OUT2 is shut down
               + [("J1", n) for n in E1_UNUSED])
NOTES = [
    "Target: Red Pitaya STEMlab 65-16 TI (schematic V1r3). J1/J2 mate E1/E2 from above.",
    "10 MHz sine -> 50 ohm -> LTC6957-2 (DC1765A-B copy) -> LVDS -> E2 23/24 -> LMK03318 PRIREF.",
    "LMK03318 must be configured for a 10 MHz reference; CLK_SEL jumper (J12) fitted selects it.",
    "DIO BNCs connect straight to the Zynq: 3.3 V only, no protection. 0 ohm links R20-R25.",
    "E2 +5 V feeds the fan and the LDO; RP limits E2 +5 V draw to 0.5 A.",
]

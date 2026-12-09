"""Self-contained symbols for the Red Pitaya 65-16 Clock and DIO Breakout.

Everything the project needs is defined here rather than pulled from the stock KiCad
libraries, so the generated project has no external symbol-library dependencies and the
pin numbering is pinned to the datasheets in ../datasheets.

Pin geometry convention: `at` is the *connection point* (the pin tip); the angle points from
the tip toward the symbol body. 0 = body to the right (pin on the left edge), 180 = body to
the left (pin on the right edge), 270 = body below (pin on the top edge), 90 = body above
(pin on the bottom edge).
"""

FONT = '(effects (font (size 1.27 1.27)))'

# Filled in by build_library(): {symbol_name: {pin_number: (x, y, angle, length)}}
# in symbol space (+Y up). The schematic generator transforms these into sheet space.
PIN_TABLE = {}
PIN_NAMES = {}
_pending = []
_names = {}


def _pin(etype, x, y, angle, number, name, length=2.54, style="line", hide=False):
    h = "\n\t\t\t\t(hide yes)" if hide else ""
    _pending.append((number, float(x), float(y), int(angle), float(length)))
    _names[number] = name
    return (f'\t\t\t(pin {etype} {style}\n'
            f'\t\t\t\t(at {x} {y} {angle})\n'
            f'\t\t\t\t(length {length}){h}\n'
            f'\t\t\t\t(name "{name}" {FONT})\n'
            f'\t\t\t\t(number "{number}" {FONT})\n'
            f'\t\t\t)')


def _rect(x1, y1, x2, y2, fill="none"):
    return (f'\t\t\t(rectangle\n\t\t\t\t(start {x1} {y1})\n\t\t\t\t(end {x2} {y2})\n'
            f'\t\t\t\t(stroke (width 0.254) (type default))\n'
            f'\t\t\t\t(fill (type {fill}))\n\t\t\t)')


def _poly(pts, width=0.254, fill="none"):
    p = " ".join(f"(xy {x} {y})" for x, y in pts)
    return (f'\t\t\t(polyline\n\t\t\t\t(pts {p})\n'
            f'\t\t\t\t(stroke (width {width}) (type default))\n'
            f'\t\t\t\t(fill (type {fill}))\n\t\t\t)')


def _circle(x, y, r, fill="none"):
    return (f'\t\t\t(circle\n\t\t\t\t(center {x} {y})\n\t\t\t\t(radius {r})\n'
            f'\t\t\t\t(stroke (width 0.254) (type default))\n'
            f'\t\t\t\t(fill (type {fill}))\n\t\t\t)')


def _prop(name, value, x, y, angle=0, hide=False, size=1.27):
    h = "\n\t\t\t(hide yes)" if hide else ""
    return (f'\t\t(property "{name}" "{value}"\n'
            f'\t\t\t(at {x} {y} {angle})\n\t\t\t(show_name no)\n\t\t\t(do_not_autoplace no){h}\n'
            f'\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size {size} {size})\n\t\t\t\t)\n\t\t\t)\n\t\t)')


def symbol(name, ref, value, footprint, datasheet, graphics, pins,
           hide_pin_numbers=False, pin_name_offset=0.508, extra_props=()):
    """Assemble one (symbol ...) block."""
    PIN_TABLE[name] = {n: (px, py, pa, pl) for n, px, py, pa, pl in _pending}
    PIN_NAMES[name] = dict(_names)
    _pending.clear()
    _names.clear()
    hp = ('\t\t(pin_numbers\n\t\t\t(hide yes)\n\t\t)\n' if hide_pin_numbers else
          '\t\t(pin_numbers\n\t\t\t(hide no)\n\t\t)\n')
    props = [
        _prop("Reference", ref, 0, 12.7),
        _prop("Value", value, 0, 10.16),
        _prop("Footprint", footprint, 0, -14, hide=True),
        _prop("Datasheet", datasheet, 0, -16, hide=True),
        _prop("Description", "", 0, -18, hide=True),
    ]
    for k, v in extra_props:
        props.append(_prop(k, v, 0, -20, hide=True))
    return (f'\t(symbol "{name}"\n'
            + hp
            + f'\t\t(pin_names\n\t\t\t(offset {pin_name_offset})\n\t\t)\n'
            + '\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n'
            + '\t\t(in_pos_files yes)\n\t\t(duplicate_pin_numbers_are_jumpers no)\n'
            + "\n".join(props) + "\n"
            + f'\t\t(symbol "{name}_0_1"\n' + "\n".join(graphics) + "\n\t\t)\n"
            + f'\t\t(symbol "{name}_1_1"\n' + "\n".join(pins) + "\n\t\t)\n"
            + '\t)')


def _box_ic(name, ref, left, right, top=(), bottom=(), w=10.16):
    """Rectangular IC: left/right are lists of (number, name), top to bottom."""
    rows = max(len(left), len(right))
    h = rows * 2.54 + 2.54
    y0 = h / 2 - 2.54
    pins = []
    for i, (n, nm) in enumerate(left):
        pins.append(_pin("passive", -w / 2 - 2.54, round(y0 - i * 2.54, 3), 0, n, nm))
    for i, (n, nm) in enumerate(right):
        pins.append(_pin("passive", w / 2 + 2.54, round(y0 - i * 2.54, 3), 180, n, nm))
    for i, (n, nm) in enumerate(top):
        pins.append(_pin("passive", round(-2.54 * (len(top) - 1) / 2 + i * 2.54, 3),
                         round(h / 2 + 2.54, 3), 270, n, nm))
    for i, (n, nm) in enumerate(bottom):
        pins.append(_pin("passive", round(-2.54 * (len(bottom) - 1) / 2 + i * 2.54, 3),
                         round(-h / 2 - 2.54, 3), 90, n, nm))
    return symbol(name, ref, name, "", "~", [_rect(-w / 2, -h / 2, w / 2, h / 2, "background")],
                  pins, pin_name_offset=1.016)


def build_library():
    syms = []

    syms.append(symbol(
        "R", "R", "R", "", "~",
        [_rect(-1.016, -2.54, 1.016, 2.54)],
        [_pin("passive", 0, 3.81, 270, "1", "~", 1.27),
         _pin("passive", 0, -3.81, 90, "2", "~", 1.27)],
        hide_pin_numbers=True, pin_name_offset=0))

    syms.append(symbol(
        "C", "C", "C", "", "~",
        [_poly([(-2.032, 0.762), (2.032, 0.762)], 0.508),
         _poly([(-2.032, -0.762), (2.032, -0.762)], 0.508)],
        [_pin("passive", 0, 3.81, 270, "1", "~", 2.794),
         _pin("passive", 0, -3.81, 90, "2", "~", 2.794)],
        hide_pin_numbers=True, pin_name_offset=0))

    # LTC6957-2, MS12 (LTC6957 datasheet rev B pin functions and DC1765A schematic):
    # 1 FILTA, 2 V+, 3 IN+, 4 IN-, 5 GND, 6 FILTB, 7 SD2, 8 OUT2+, 9 OUT2-,
    # 10 OUT1-, 11 OUT1+, 12 SD1.
    syms.append(_box_ic(
        "LTC6957-2", "U",
        left=[("3", "IN+"), ("4", "IN-"), ("1", "FILTA"), ("6", "FILTB"), ("12", "SD1"), ("7", "SD2")],
        right=[("11", "OUT1+"), ("10", "OUT1-"), ("8", "OUT2+"), ("9", "OUT2-")],
        top=[("2", "V+")], bottom=[("5", "GND")], w=20.32))

    # TPS7A20 DBV (SOT-23-5), TI SBVS338 pin functions: 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT.
    syms.append(_box_ic(
        "TPS7A20", "U",
        left=[("1", "IN"), ("3", "EN")], right=[("5", "OUT"), ("4", "NC")],
        bottom=[("2", "GND")], w=15.24))

    # Coax jack: pin 1 = centre contact, pin 2 = body/shell legs.
    syms.append(symbol(
        "Conn_Coax", "J", "Conn_Coax", "", "~",
        [_circle(0, 0, 3.302), _circle(0, 0, 0.762, fill="outline"),
         _poly([(0, -3.302), (0, -5.08)])],
        [_pin("passive", -7.62, 0, 0, "1", "In"),
         _pin("passive", 0, -7.62, 90, "2", "Ext")],
        pin_name_offset=0.508))

    # 2xN: odd pins on the left, even on the right, pin 1 at the top (IDC numbering).
    for rows in (3, 13):
        top = 1.27 * (rows - 1)
        pins = []
        for i in range(rows):
            y = round(top - i * 2.54, 3)
            pins.append(_pin("passive", -5.08, y, 0, str(2 * i + 1), f"Pin_{2 * i + 1}"))
            pins.append(_pin("passive", 5.08, y, 180, str(2 * i + 2), f"Pin_{2 * i + 2}"))
        syms.append(symbol(f"Conn_02x{rows:02d}", "J", f"Conn_02x{rows:02d}", "", "~",
                           [_rect(-2.54, -top - 1.27, 2.54, top + 1.27)], pins, pin_name_offset=1.016))

    for n in (2,):
        top = 1.27 * (n - 1)
        syms.append(symbol(f"Conn_01x0{n}", "J", f"Conn_01x0{n}", "", "~",
                           [_rect(-1.27, -top - 2.54, 1.27, top + 2.54)],
                           [_pin("passive", -5.08, round(top - k * 2.54, 3), 0, str(k + 1),
                                 f"Pin_{k + 1}") for k in range(n)],
                           pin_name_offset=1.27))

    syms.append(symbol(
        "MountingHole", "H", "MountingHole", "", "~",
        [_circle(0, 0, 1.27)],
        [],
        hide_pin_numbers=True, pin_name_offset=0))

    return ('(kicad_symbol_lib\n\t(version 20251024)\n'
            '\t(generator "rp_bnc_generator")\n\t(generator_version "10.0")\n'
            + "\n".join(syms) + "\n)\n")


if __name__ == "__main__":
    import sys, os
    out = sys.argv[1] if len(sys.argv) > 1 else "RPBNC.kicad_sym"
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, "w", encoding="utf-8").write(build_library())
    print("wrote", out)

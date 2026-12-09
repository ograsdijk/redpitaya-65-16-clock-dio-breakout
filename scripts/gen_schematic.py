"""Emit the generated Red Pitaya 65-16 Clock and DIO Breakout schematic from design.py.

Connections are made with net labels on short stubs at every pin rather than by
routing wire geometry between pins. That produces exactly the same netlist and
keeps the generator robust; every pin states the net it is on. Parts are laid out
in rows by function: E1 and the DIO BNCs, E2 and its jumpers, the clock buffer, power.
"""
import hashlib
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design
import symbols

LIB = "RPBNC"
STUB = 2.54
GRID = 1.27

ROWS = [["J1", "R20", "R21", "R22", "R23", "R24", "R25"],
        ["J6", "J7", "J8", "J9", "J10", "J11"],
        ["J2", "J4", "J12", "J13", "H1", "H2", "H3", "H4"],
        ["J5", "R1", "C1", "C2", "R2", "U1", "R3", "R4", "R5"],
        ["R7", "JP1", "R9", "R10", "C3", "C4", "C5"],
        ["U2", "C7", "C8"]]
ROW_Y = [75, 135, 195, 265, 320, 370]
COL_W = [52, 40, 52, 44, 44, 44]
BLOCKS = [(20, 45, 440, 112, "E1 (DIO) -> 0 OHM LINKS -> DIO0..DIO5 BNCs"),
          (20, 168, 440, 52, "E2: CLK PAIR 23/24, CLK_SEL 21 (J12), +5 V FAN (J13). J4 = UNPOPULATED PASS-THROUGH (NO CLK PAIR)"),
          (20, 238, 500, 100, "10 MHz SINE -> 50 OHM -> LTC6957-2 (ADI DC1765A-B COPY) -> LVDS -> E2 23/24. FILTA/FILTB ON JP1, OUT2 OFF"),
          (20, 352, 300, 40, "+3V3C: TPS7A2033 LOW-NOISE LDO FROM E2 +5 V")]


def snap(v):
    """Schematic coordinates must land on the 50 mil grid or ERC reports off-grid endpoints."""
    return round(round(v / GRID) * GRID, 4)


def uid(*parts):
    """Deterministic UUIDs so regenerating the file produces no spurious diffs."""
    h = hashlib.sha1("|".join(str(p) for p in parts).encode()).hexdigest()
    return f"{h[:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:32]}"


ROOT_UUID = uid("root", design.PROJECT)


def xform(px, py, rot):
    """Symbol-space (+Y up) offset -> sheet-space (+Y down) offset."""
    dx, dy = px, -py
    if rot == 90:
        dx, dy = dy, -dx
    elif rot == 180:
        dx, dy = -dx, -dy
    elif rot == 270:
        dx, dy = -dy, dx
    return dx, dy


def pin_geometry(sym, num, ox, oy, rot):
    """Return (tip_xy, outward_unit_vector) for one pin of a placed symbol."""
    px, py, angle, _ = symbols.PIN_TABLE[sym][num]
    dx, dy = xform(px, py, rot)
    tip = (round(ox + dx, 4), round(oy + dy, 4))
    # The pin angle points from the tip toward the body; outward is its negation.
    a = math.radians(angle)
    odx, ody = xform(-math.cos(a), -math.sin(a), rot)
    return tip, (round(odx, 4), round(ody, 4))


def label_angle(dx, dy):
    if abs(dx) >= abs(dy):
        return 0 if dx > 0 else 180
    return 0


def s_wire(x1, y1, x2, y2, tag):
    return (f'\t(wire\n\t\t(pts\n\t\t\t(xy {x1} {y1}) (xy {x2} {y2})\n\t\t)\n'
            f'\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type default)\n\t\t)\n'
            f'\t\t(uuid "{uid("w", tag)}")\n\t)')


def s_label(name, x, y, angle, tag):
    just = "left bottom" if angle in (0, 90) else "right bottom"
    return (f'\t(label "{name}"\n\t\t(at {x} {y} {angle})\n'
            f'\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n'
            f'\t\t\t(justify {just})\n\t\t)\n'
            f'\t\t(uuid "{uid("l", tag)}")\n\t)')


def s_text(x, y, size, txt, tag):
    return (f'\t(text "{txt}"\n\t\t(exclude_from_sim no)\n\t\t(at {x} {y} 0)\n'
            f'\t\t(effects\n\t\t\t(font\n\t\t\t\t(size {size} {size})\n\t\t\t)\n'
            f'\t\t\t(justify left bottom)\n\t\t)\n'
            f'\t\t(uuid "{uid("t", tag)}")\n\t)')


def s_box(x, y, w, h, tag):
    return (f'\t(rectangle\n\t\t(start {x} {y})\n\t\t(end {x + w} {y + h})\n'
            f'\t\t(stroke\n\t\t\t(width 0.2)\n\t\t\t(type dash)\n\t\t)\n'
            f'\t\t(fill\n\t\t\t(type none)\n\t\t)\n'
            f'\t\t(uuid "{uid("bx", tag)}")\n\t)')


SMALL = ("R", "C")
TINY = ("MountingHole",)


def field_positions(sym, x, y):
    """Reference/value placement that keeps clear of the net labels on the stubs."""
    if sym in TINY:
        return (x + 3.0, y - 1.0), (x + 3.0, y + 1.5), False
    if sym in SMALL:
        return (x + 2.8, y - 1.3), (x + 2.8, y + 2.2), False
    ext = max(abs(xform(px, py, 0)[1]) for px, py, _a, _l in symbols.PIN_TABLE[sym].values())
    return (x, y - ext - 6.5), (x, y + ext + 7.5), False


def s_symbol(c, x, y):
    ref, sym = c["ref"], c["sym"]
    dnp = "yes" if c["dnp"] else "no"
    non_bom = sym == "MountingHole" or c["dnp"]
    in_bom = "no" if non_bom else "yes"
    (rx, ry), (vx, vy), hide_val = field_positions(sym, x, y)
    props = [
        ("Reference", ref, rx, ry, False),
        ("Value", c["value"], vx, vy, hide_val),
        ("Footprint", c["fp"], x, y + 15, True),
        ("Datasheet", "", x, y + 17, True),
        ("Description", c.get("desc", ""), x, y + 19, True),
        ("LCSC", c["lcsc"], x, y + 21, True),
        ("MPN", c["mpn"], x, y + 23, True),
        ("JLC_Class", c["cls"], x, y + 25, True),
    ]
    out = [f'\t(symbol\n\t\t(lib_id "{LIB}:{sym}")\n\t\t(at {x} {y} 0)\n\t\t(unit 1)\n'
           f'\t\t(exclude_from_sim no)\n\t\t(in_bom {in_bom})\n\t\t(on_board yes)\n'
           f'\t\t(dnp {dnp})\n\t\t(fields_autoplaced no)\n'
           f'\t\t(uuid "{uid("sym", ref)}")']
    for name, val, px, py, hide in props:
        h = "\n\t\t\t(hide yes)" if hide else ""
        out.append(f'\t\t(property "{name}" "{val}"\n\t\t\t(at {px} {py} 0)\n'
                   f'\t\t\t(show_name no)\n\t\t\t(do_not_autoplace no){h}\n'
                   f'\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n\t\t\t)\n\t\t)')
    for num in symbols.PIN_TABLE[sym]:
        out.append(f'\t\t(pin "{num}"\n\t\t\t(uuid "{uid("p", ref, num)}")\n\t\t)')
    out.append(f'\t\t(instances\n\t\t\t(project "{design.PROJECT}"\n'
               f'\t\t\t\t(path "/{ROOT_UUID}"\n'
               f'\t\t\t\t\t(reference "{ref}")\n\t\t\t\t\t(unit 1)\n\t\t\t\t)\n\t\t\t)\n\t\t)')
    out.append("\t)")
    return "\n".join(out)


def lib_symbols_block():
    """Re-emit the symbol library inline, renamed into the project namespace."""
    lib = symbols.build_library()
    body = lib.split("\n", 4)[4].rsplit(")", 1)[0]
    body = body.replace('\t(symbol "', f'\t\t(symbol "{LIB}:', 1)
    body = body.replace('\n\t(symbol "', f'\n\t\t(symbol "{LIB}:')
    body = "\n".join(("\t" + ln if ln.strip() and not ln.startswith(f'\t\t(symbol "{LIB}:')
                      else ln) for ln in body.split("\n"))
    return "\t(lib_symbols\n" + body + "\n\t)"


def build():
    out = [
        '(kicad_sch',
        '\t(version 20250610)',
        '\t(generator "rp_bnc_generator")',
        '\t(generator_version "10.0")',
        f'\t(uuid "{ROOT_UUID}")',
        '\t(paper "A2")',
        '\t(title_block',
        f'\t\t(title "{design.TITLE}")',
        f'\t\t(date "{design.DATE}")',
        f'\t\t(rev "{design.REV}")',
        '\t\t(company "")',
        '\t\t(comment 1 "Red Pitaya 65-16 TI daughter board: 10 MHz -> LTC6957-2 -> ext clock; DIO0-5 to BNC.")',
        '\t\t(comment 2 "DIO BNCs are unprotected 3.3 V FPGA pins.")',
        '\t)',
        lib_symbols_block(),
    ]
    for i, (x, y, w, h, title) in enumerate(BLOCKS):
        out.append(s_box(x, y, w, h, i))
        out.append(s_text(x + 1.5, y - 1.2, 1.7, title, f"bh{i}"))
    out.append(s_text(snap(20), snap(25), 2.5, f"{design.TITLE}   Rev {design.REV}", "title"))
    for i, txt in enumerate(design.NOTES):
        out.append(s_text(snap(340), snap(362 + i * 5), 1.6, txt, f"n{i}"))

    by_ref = {c["ref"]: c for c in design.COMPONENTS}
    placed = [r for row in ROWS for r in row]
    assert sorted(placed) == sorted(by_ref), "every component needs a schematic row"
    for ri, row in enumerate(ROWS):
        for ci, ref in enumerate(row):
            c = by_ref[ref]
            ox, oy = snap(45 + ci * COL_W[ri]), snap(ROW_Y[ri])
            out.append(s_symbol(c, ox, oy))
            for num in symbols.PIN_TABLE[c["sym"]]:
                net = c["nets"].get(num)
                if net is None:
                    assert (ref, num) in design.NO_CONNECTS, f"{ref}.{num} has no net"
                    tip, _ = pin_geometry(c["sym"], num, ox, oy, 0)
                    out.append(f'\t(no_connect\n\t\t(at {tip[0]} {tip[1]})\n'
                               f'\t\t(uuid "{uid("nc", ref, num)}")\n\t)')
                    continue
                tip, (dx, dy) = pin_geometry(c["sym"], num, ox, oy, 0)
                ex = round(tip[0] + dx * STUB, 4)
                ey = round(tip[1] + dy * STUB, 4)
                out.append(s_wire(tip[0], tip[1], ex, ey, f'{ref}.{num}'))
                out.append(s_label(net, ex, ey, label_angle(dx, dy), f'{ref}.{num}'))

    out.append('\t(sheet_instances\n\t\t(path "/"\n\t\t\t(page "1")\n\t\t)\n\t)')
    out.append('\t(embedded_fonts no)')
    out.append(')')
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    path = sys.argv[1]
    open(path, "w", encoding="utf-8", newline="\n").write(build())
    print("wrote", path)

"""Generate the project-local footprint in hardware/RPBNC.pretty.

    BNC_SAMZO_BNC-KYWE-295-W4-N_Horizontal
        SAMZO BNC-KYWE-295-W4-N (LCSC C41416668), right-angle PCB jack with an
        M12 panel nut. Drawing BNCKYWE-P03900 (datasheets/SAMZO_BNC-KYWE-295-W4-N_C41416668.pdf):
        10 x 10 mm body, four shell legs on an 8 x 8 mm square, centre pin in the
        middle, 29.5 mm from the rear face to the bayonet tip, axis 7.0 mm from
        the PCB, M12 x 0.75 thread (nut 13.95 mm AF, washer 15.5 mm).
        Origin = centre pin; the barrel points toward -Y; the PCB edge belongs at
        the body front face, y = -5.
"""
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hardware", "RPBNC.pretty")
NAME = "BNC_SAMZO_BNC-KYWE-295-W4-N_Horizontal"


def line(layer, a, b, w):
    return (f'\t(fp_line\n\t\t(start {a[0]} {a[1]})\n\t\t(end {b[0]} {b[1]})\n'
            f'\t\t(stroke\n\t\t\t(width {w})\n\t\t\t(type solid)\n\t\t)\n\t\t(layer "{layer}")\n\t)')


def rect(layer, x1, y1, x2, y2, w):
    return "\n".join(line(layer, a, b, w) for a, b in
                     [((x1, y1), (x2, y1)), ((x2, y1), (x2, y2)), ((x2, y2), (x1, y2)), ((x1, y2), (x1, y1))])


def pad(num, x, y, size, drill, shape="circle"):
    return (f'\t(pad "{num}" thru_hole {shape}\n\t\t(at {x} {y})\n\t\t(size {size} {size})\n'
            f'\t\t(drill {drill})\n\t\t(layers "*.Cu" "*.Mask")\n\t\t(remove_unused_layers no)\n\t)')


def text(kind, val, y, layer, hide=False):
    h = "\n\t\t(hide yes)" if hide else ""
    return (f'\t(property "{kind}" "{val}"\n\t\t(at 0 {y} 0)\n\t\t(layer "{layer}"){h}\n'
            f'\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1 1)\n\t\t\t\t(thickness 0.15)\n\t\t\t)\n\t\t)\n\t)')


def bnc():
    body, tip, thread_end = 5.0, -24.5, -11.4
    items = [
        f'(footprint "{NAME}"',
        '\t(version 20241229)',
        '\t(generator "rp_bnc_generator")',
        '\t(generator_version "10.0")',
        '\t(layer "F.Cu")',
        '\t(descr "SAMZO BNC-KYWE-295-W4-N right-angle PCB BNC jack, M12 panel nut, drawing BNCKYWE-P03900. '
        'Axis 7.0 mm from PCB. PCB edge at the body front face (y=-5).")',
        '\t(tags "BNC right angle bulkhead")',
        text("Reference", "REF**", 7.0, "F.SilkS"),
        text("Value", NAME, 8.5, "F.Fab"),
        text("Datasheet", "", 0, "F.Fab", True),
        text("Description", "", 0, "F.Fab", True),
        '\t(attr through_hole)',
        rect("F.Fab", -body, -body, body, body, 0.1),
        rect("F.Fab", -6.0, thread_end, 6.0, -body, 0.1),
        rect("F.Fab", -4.8, tip, 4.8, thread_end, 0.1),
        line("Dwgs.User", (-9, -body), (9, -body), 0.1),
        rect("F.CrtYd", -6.25, tip - 0.25, 6.25, body + 0.25, 0.05),
        pad("1", 0, 0, 2.0, 1.2),
    ]
    for x in (-4.0, 4.0):
        for y in (-4.0, 4.0):
            items.append(pad("2", x, y, 2.4, 1.5))
    items.append(')')
    return "\n".join(items) + "\n"


def main():
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, NAME + ".kicad_mod"), "w", encoding="utf-8", newline="\n") as f:
        f.write(bnc())
    print("wrote", NAME)


if __name__ == "__main__":
    main()

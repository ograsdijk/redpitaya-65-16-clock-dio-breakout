"""Assert the exported JLC CPL against the finished board.

Run with KiCad's bundled Python. Every placement must sit on the footprint origin
(or on the pad centroid where design.JLC says EasyEDA's origin is the body centre),
and every orientation-sensitive part must carry the JLC rotation written out by
hand below, so a change to placement, footprint or exporter that silently turns a
part fails the build.
"""
import csv
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "..", "hardware", design.PROJECT + ".kicad_pcb")
CPL = os.path.join(HERE, "..", "fab", "CPL_jlcpcb.csv")
MM = pcbnew.ToMM
ROT = {
    # ref: (allowed JLC rotations, why)
    "U1": ({270.0}, "LTC6957 placed at 0 deg, pin 1 top-left; EasyEDA MSOP pin 1 bottom-left"),
    "U2": ({180.0}, "TPS7A20 placed at 0 deg, pins 1-3 on -X; EasyEDA SOT-23-5 has them on +X"),
    "J13": ({180.0}, "fan PH connector at 0 deg; EasyEDA pin 1 at +X"),
    "JP1": ({0.0}, "2x3 at 90 deg, rows along X like EasyEDA (unpolarised)"),
    "J12": ({0.0}, "1x2 at 90 deg, along X like EasyEDA (unpolarised)"),
    "J1": ({0.0, 180.0}, "2x13 socket rows along X (unpolarised; either turn fits)"),
    "J2": ({0.0, 180.0}, "2x13 socket rows along X (unpolarised; either turn fits)"),
}


def main():
    b = pcbnew.LoadBoard(PCB)
    org = b.GetDesignSettings().GetAuxOrigin()
    fps = {f.GetReference(): f for f in b.GetFootprints()}
    with open(CPL, encoding="utf-8-sig", newline="") as f:
        rows = {r["Designator"]: r for r in csv.DictReader(f)}
    lcsc = {c["ref"]: c["lcsc"] for c in design.COMPONENTS}
    bad = []
    for ref, r in sorted(rows.items()):
        fp = fps[ref]
        j = design.JLC.get(lcsc[ref], {})
        if j.get("origin") == "centroid":
            pts = [p.GetPosition() for p in fp.Pads()]
            x, y = sum(p.x for p in pts) / len(pts), sum(p.y for p in pts) / len(pts)
        else:
            x, y = fp.GetPosition().x, fp.GetPosition().y
        want = (MM(x - org.x), -MM(y - org.y))
        got = (float(r["Mid X"]), float(r["Mid Y"]))
        side = "Bottom" if fp.IsFlipped() else "Top"
        rot = float(r["Rotation"]) % 360
        ok = abs(got[0] - want[0]) < 0.01 and abs(got[1] - want[1]) < 0.01 and r["Layer"] == side
        if ref in ROT:
            ok = ok and rot in ROT[ref][0]
            print(f"{ref}: ({got[0]}, {got[1]}) {side} {rot:g} deg  {'ok' if ok else 'WRONG'}  - {ROT[ref][1]}")
        if not ok:
            print(f"{ref}: CPL ({got[0]}, {got[1]}) {r['Layer']} {rot:g}, expected ({want[0]:.4f}, {want[1]:.4f}) {side}")
            bad.append(ref)
    missing = set(ROT) - set(rows)
    if missing:
        bad += sorted(missing)
    if bad:
        raise SystemExit(f"CPL check failed for {bad}")
    print(f"check_cpl: {len(rows)} placements match the board; orientation-sensitive rotations as expected")


if __name__ == "__main__":
    main()

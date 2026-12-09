"""Independent assertions on the finished PCB.

Run with KiCad's bundled Python. ERC/DRC prove the board matches the schematic;
this proves the schematic and copper are what we meant: header pins against the
Red Pitaya pinout (schematic V1r3), the LTC6957-2 and TPS7A20 pinning against
their datasheets, the matched DIO delays and LVDS pair lengths measured from the
copper, socket pins on the RP header grid, and the BNC row on the board edge.
"""
import math
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design
import layout

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "..", "hardware", design.PROJECT + ".kicad_pcb")
MM = pcbnew.ToMM

# Red Pitaya 65-16 TI schematic V1r3, extension connectors (see REQUIREMENTS.md).
E1 = {"1": "+3V3", "2": "+3V3", "25": "GND", "26": "GND"}
E1.update({str(3 + 2 * i): f"DIO{i}_P" for i in range(6)})
E2 = {"1": "+5V", "21": "CLK_SEL", "23": "CLK_P", "24": "CLK_N", "25": "GND", "26": "GND"}
# LTC6957-2 MSOP-12 (datasheet pin functions); OUT2 open, SD2 high.
U1 = {"1": "FILTA", "2": "+3V3C", "3": "IN_P", "4": "IN_N", "5": "GND", "6": "FILTB",
      "7": "SD2", "10": "OUT1_N", "11": "OUT1_P", "12": "GND"}
# TPS7A20 SOT-23-5 (DBV): 1 IN, 2 GND, 3 EN, 5 OUT.
U2 = {"1": "+5V", "2": "GND", "3": "+5V", "5": "+3V3C"}
# Exact pad sets of the signal nets that leave the board.
NETS = {"CLK_P": {"R3.2", "R5.1", "J2.23"}, "CLK_N": {"R4.2", "R5.2", "J2.24"},
        "OUT1_P": {"U1.11", "R3.1"}, "OUT1_N": {"U1.10", "R4.1"},
        "SD2": {"U1.7", "R7.1"}, "REF_IN": {"J5.1", "R1.1", "C1.1"}}
for i in range(6):
    NETS[f"DIO{i}_P"] = {f"J1.{3 + 2 * i}", f"R{20 + i}.1"}
    NETS[f"DIO{i}_BNC"] = {f"R{20 + i}.2", f"J{6 + i}.1"}
DIO_SPREAD_PS = 1.0      # model-to-copper agreement; the eps_eff model sets real accuracy
PAIR_MM = 0.05


def main():
    fails = []

    def check(ok, msg):
        print(("ok    " if ok else "FAIL  ") + msg)
        if not ok:
            fails.append(msg)

    b = pcbnew.LoadBoard(PCB)
    fps = {f.GetReference(): f for f in b.GetFootprints()}

    def net(ref, pad):
        return next(p.GetNetname() for p in fps[ref].Pads() if p.GetNumber() == pad).lstrip("/")

    for ref, table in (("J1", E1), ("J2", E2), ("U1", U1), ("U2", U2)):
        for pad, want in table.items():
            got = net(ref, pad)
            check(got == want, f"{ref}.{pad} = {want} (got {got})")
    check(all(net("U1", n).startswith("unconnected") for n in ("8", "9")), "U1 OUT2+/- (8, 9) open")
    check(all(net("J4", n).startswith("unconnected") for n in ("23", "24")),
          "E2 pass-through J4 has no clock-pair stubs (pins 23/24 unconnected)")

    members = {}
    for ref, fp in fps.items():
        for p in fp.Pads():
            members.setdefault(p.GetNetname().lstrip("/"), set()).add(f"{ref}.{p.GetNumber()}")
    for nm, want in NETS.items():
        check(members.get(nm) == want, f"net {nm} = {sorted(want)}")

    # Matched routes, measured from the copper (F.Cu/In2 delay per layout.PS_MM;
    # a via counts as layout.VIA_MM of In2; the 0603 link body is common to all).
    ps = {pcbnew.F_Cu: layout.PS_MM["F.Cu"], pcbnew.In2_Cu: layout.PS_MM["In2.Cu"]}
    delay, length = {}, {}
    for t in b.GetTracks():
        nm = t.GetNetname().lstrip("/")
        key = nm.split("_")[0] if nm.startswith("DIO") else nm
        if t.Type() == pcbnew.PCB_VIA_T:
            d, L = layout.VIA_MM * ps[pcbnew.In2_Cu], 0.0
        else:
            L = MM(t.GetLength())
            if nm.startswith("DIO") and t.GetLayer() not in ps:
                check(False, f"{nm} track on an unexpected layer")
                continue
            d = L * ps.get(t.GetLayer(), 0.0)
        delay[key] = delay.get(key, 0.0) + d
        length[key] = length.get(key, 0.0) + L
    dio = [delay[f"DIO{i}"] for i in range(6)]
    check(max(dio) - min(dio) < DIO_SPREAD_PS,
          f"DIO0-5 delays {min(dio):.2f}-{max(dio):.2f} ps (spread < {DIO_SPREAD_PS} ps)")
    # The LVDS pair: shortest copper path U1 pin -> 0 ohm link -> E2 pin (the R5
    # stub hangs off the lane and is not part of it).
    def path(nm, a, z):
        pad = lambda s: next(p.GetPosition() for p in fps[s.split(".")[0]].Pads()
                             if p.GetNumber() == s.split(".")[1])
        key = lambda v: (round(MM(v.x), 3), round(MM(v.y), 3))
        g = {}
        for t in b.GetTracks():
            if t.GetNetname() == "/" + nm and t.Type() != pcbnew.PCB_VIA_T:
                u, v, L = key(t.GetStart()), key(t.GetEnd()), MM(t.GetLength())
                g.setdefault(u, []).append((v, L)); g.setdefault(v, []).append((u, L))
        dist, todo = {key(pad(a)): 0.0}, [key(pad(a))]
        while todo:
            u = min(todo, key=dist.get); todo.remove(u)
            for v, L in g.get(u, []):
                if dist[u] + L < dist.get(v, 1e9):
                    dist[v] = dist[u] + L; todo.append(v)
        return dist.get(key(pad(z)), math.inf)
    p_len = path("OUT1_P", "U1.11", "R3.1") + path("CLK_P", "R3.2", "J2.23")
    n_len = path("OUT1_N", "U1.10", "R4.1") + path("CLK_N", "R4.2", "J2.24")
    check(abs(p_len - n_len) < PAIR_MM, f"LVDS pair U1 -> E2: P {p_len:.3f} mm, N {n_len:.3f} mm")

    # Socket pins on the RP header grid (sheet 12 drawing, layout.py).
    for ref, oy, ey in (("J1", layout.E1_ODD_Y, layout.E1_EVEN_Y), ("J2", layout.E2_ODD_Y, layout.E2_EVEN_Y)):
        worst = 0.0
        for p in fps[ref].Pads():
            n = int(p.GetNumber())
            want = layout.k(layout.hdr_x(n), oy if n % 2 else ey)
            worst = max(worst, math.hypot(MM(p.GetPosition().x) - want[0], MM(p.GetPosition().y) - want[1]))
        check(worst < 0.005 and fps[ref].IsFlipped(), f"{ref} on the bottom, pins on the RP header grid ({worst:.4f} mm)")

    # BNC row: bottom side, axis on BNC_Y, 17.78 mm pitch, body front 0.5 mm behind the edge.
    xs = []
    for ref in layout.BNC_ORDER:
        c = next(p.GetPosition() for p in fps[ref].Pads() if p.GetNumber() == "1")
        xs.append(MM(c.x))
        check(fps[ref].IsFlipped() and abs(MM(c.y) - layout.k(0, layout.BNC_Y)[1]) < 0.005,
              f"{ref} on the bottom, centre pin on the row axis")
    check(all(abs((b2 - b1) - layout.BNC_PITCH) < 0.005 for b1, b2 in zip(xs, xs[1:])),
          f"BNC pitch {layout.BNC_PITCH} mm")
    edge = min(y for x, y in layout.OUTLINE)
    check(abs((layout.BNC_Y - 5.0) - edge - 0.5) < 0.005, "BNC body faces 0.5 mm behind the board edge")

    # Every M3 standoff hole on the RP's holes.
    for ref, (X, Y, _, _) in ((r, layout.PLACE[r]) for r in ("H1", "H2", "H3", "H4")):
        q = fps[ref].GetPosition()
        check(abs(MM(q.x) - layout.k(X, Y)[0]) < 0.005 and abs(MM(q.y) - layout.k(X, Y)[1]) < 0.005,
              f"{ref} on RP hole ({X}, {Y})")

    # JLC legend minimums (KiCad's DRC checks none of these): 0.15 mm lines, text at least
    # 1.0 mm high with 0.15 mm strokes, and 0.15 mm from any pad on the same side.
    SILK = (pcbnew.F_SilkS, pcbnew.B_SilkS)
    items = [d for d in b.GetDrawings() if d.GetLayer() in SILK]
    items += [g for f in b.GetFootprints() for g in f.GraphicalItems() if g.GetLayer() in SILK]
    items += [t for f in b.GetFootprints() for t in (f.Reference(), f.Value())
              if t.IsVisible() and t.GetLayer() in SILK]
    thin = [i for i in items if isinstance(i, pcbnew.PCB_TEXT)
            and (MM(i.GetTextHeight()) < 0.999 or MM(i.GetTextThickness()) < 0.149)]
    thin += [i for i in items if not isinstance(i, pcbnew.PCB_TEXT) and MM(i.GetWidth()) < 0.149]
    check(not thin, f"silkscreen at JLC minimums ({len(thin)} items below)")
    gap = pcbnew.FromMM(0.15)
    close = []
    for i in items:
        cu = pcbnew.F_Cu if i.GetLayer() == pcbnew.F_SilkS else pcbnew.B_Cu
        shape = i.GetEffectiveShape()
        for f in b.GetFootprints():
            for p in f.Pads():
                if p.IsOnLayer(cu) and shape.Collide(p.GetEffectiveShape(cu), gap):
                    close.append(f"{f.GetReference()}.{p.GetNumber()}")
    check(not close, f"silkscreen 0.15 mm from pads ({', '.join(sorted(set(close))[:8])})")

    if fails:
        raise SystemExit(f"check_design: {len(fails)} failures")
    print("check_design: all assertions pass")


if __name__ == "__main__":
    main()

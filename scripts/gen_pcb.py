"""Build RedPitaya_65-16_Clock_DIO_Breakout.kicad_pcb with pcbnew.

Run with KiCad's bundled interpreter (needs numpy for router.py):
    "%LOCALAPPDATA%/Programs/KiCad/10.0/bin/python.exe" gen_pcb.py out.kicad_pcb

Stackup (JLC04161H-7628, 1.6 mm): F.Cu signals + GND pour, In1.Cu solid GND,
In2.Cu signals + GND pour, B.Cu GND pour (the BNC bodies sit on it; no signal
copper under them). 50 ohm: 0.36 mm on F.Cu over In1 (0.21 mm prepreg).
Placement is in layout.py (Red Pitaya coordinates); routing uses router.py.
"""
import math
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design
import gen_schematic
import layout
import router

HERE = os.path.dirname(os.path.abspath(__file__))
KICAD_BIN = os.environ.get("KICAD_BIN") or os.path.join(os.environ["LOCALAPPDATA"], "Programs", "KiCad", "10.0", "bin")
FPBASE = os.path.join(KICAD_BIN, "..", "share", "kicad", "footprints")
PRJ_FP = os.path.join(HERE, "..", "hardware", "RPBNC.pretty")
SILK_W = 0.15   # JLC legend minimums: 0.15 mm line, 1.0 mm text height, 0.15 mm stroke
SILK_H = 1.0
MM = pcbnew.FromMM
LAYER = {"F.Cu": pcbnew.F_Cu, "In1.Cu": pcbnew.In1_Cu, "In2.Cu": pcbnew.In2_Cu, "B.Cu": pcbnew.B_Cu}
CU = list(LAYER)
SIG = ("F.Cu", "In2.Cu")
VIA_D, VIA_DRILL = 0.6, 0.3
CLR = 0.2
R_CLR = CLR + 0.05  # router clearance: 0.05 mm margin over its 0.05 mm raster
W50 = 0.36          # 50 ohm microstrip on F.Cu (and In2 against B.Cu)
W_LVDS = 0.2
W_PWR = 0.5
W_SIG = 0.25


def vec(x, y):
    return pcbnew.VECTOR2I(MM(x), MM(y))


def mm(v):
    return round(pcbnew.ToMM(v), 4)


def load_fp(fpid):
    lib, name = fpid.split(":")
    d = PRJ_FP if lib == "RPBNC" else os.path.join(FPBASE, lib + ".pretty")
    fp = pcbnew.FootprintLoad(d, name)
    if fp is None:
        raise SystemExit(f"footprint not found: {fpid}")
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    # JLC legend minimum: 0.15 mm lines. KiCad's library draws silkscreen at 0.12 mm.
    for g in fp.GraphicalItems():
        if g.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS) and isinstance(g, pcbnew.PCB_SHAPE):
            g.SetWidth(max(g.GetWidth(), MM(SILK_W)))
    return fp


def pads_xy(fp):
    out = {}
    for p in fp.Pads():
        out.setdefault(p.GetNumber(), (mm(p.GetPosition().x), mm(p.GetPosition().y)))
    return out


def orient(fp, rot, side):
    fp.SetPosition(vec(0, 0))
    if fp.IsFlipped():
        fp.Flip(vec(0, 0), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetOrientationDegrees(rot)
    if side == "B":
        fp.Flip(vec(0, 0), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)


def place_by_pins(fp, side, target, check):
    """Try the four rotations; keep the one for which check(pad offsets) holds, then
    move pin 1 onto target (KiCad mm)."""
    for rot in (0, 90, 180, 270):
        orient(fp, rot, side)
        if check(fp):
            p1 = pads_xy(fp)["1"]
            fp.SetPosition(vec(target[0] - p1[0], target[1] - p1[1]))
            return rot
    raise SystemExit(f"no orientation fits {fp.GetReference()}")


def socket_ok(fp):
    p = pads_xy(fp)
    # pin 3 one pitch toward -X (RP +X runs with KiCad +X), pin 2 one pitch toward
    # KiCad +Y (the even row is the lower-Y row in RP coordinates on both headers)
    return (abs(p["3"][0] - p["1"][0] + 2.54) < 0.01 and abs(p["3"][1] - p["1"][1]) < 0.01
            and abs(p["2"][1] - p["1"][1] - 2.54) < 0.01 and abs(p["2"][0] - p["1"][0]) < 0.01)


def bnc_ok(fp):
    c = fp.GetCourtyard(pcbnew.B_CrtYd).BBox().Centre()
    p1 = pads_xy(fp)["1"]
    return mm(c.y) - p1[1] > 5 and abs(mm(c.x) - p1[0]) < 0.01   # barrel toward KiCad +Y


def poly_contains(poly, x, y):
    inside = False
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


def build(out_path):
    board = pcbnew.BOARD()
    board.SetCopperLayerCount(4)
    ds = board.GetDesignSettings()
    ds.SetCopperLayerCount(4)
    ds.m_TrackMinWidth = MM(0.15)
    ds.m_ViasMinSize = MM(VIA_D)
    ds.m_MinThroughDrill = MM(VIA_DRILL)
    ds.m_CopperEdgeClearance = MM(0.3)
    ds.m_NetSettings.GetDefaultNetclass().SetClearance(MM(CLR))

    import symbols
    symbols.build_library()
    by_ref = {c["ref"]: c for c in design.COMPONENTS}
    nc_net = {(r, n): f"unconnected-({r}-{symbols.PIN_NAMES[by_ref[r]['sym']][n]}-Pad{n})"
              for r, n in design.NO_CONNECTS}
    netnames = sorted({n for c in design.COMPONENTS for n in c["nets"].values()})
    for nm in netnames:
        board.Add(pcbnew.NETINFO_ITEM(board, "/" + nm))
    net = {nm: board.FindNet("/" + nm) for nm in netnames}
    code = {nm: net[nm].GetNetCode() for nm in netnames}

    fps = {}
    for c in design.COMPONENTS:
        fp = load_fp(c["fp"])
        ref = c["ref"]
        fp.SetReference(ref)
        fp.SetValue(c["value"])
        board.Add(fp)
        X, Y, rot, side = layout.PLACE[ref]
        target = layout.k(X, Y)
        if ref in ("J1", "J2"):
            place_by_pins(fp, side, target, socket_ok)
        elif ref in layout.BNC_ORDER:
            place_by_pins(fp, side, target, bnc_ok)
        else:
            orient(fp, rot, side)
            fp.SetPosition(vec(*target))
        fp.SetDNP(c["dnp"])
        fp.SetPath(pcbnew.KIID_PATH("/" + gen_schematic.uid("sym", ref)))
        for kk, v in (("Description", c.get("desc", "")), ("LCSC", c["lcsc"]),
                      ("MPN", c["mpn"]), ("JLC_Class", c["cls"]), ("Datasheet", "")):
            fp.SetField(kk, v)
        for f in fp.GetFields():
            if f.GetName() != "Reference":
                f.SetVisible(False)
                f.SetLayer(pcbnew.B_Fab if side == "B" else pcbnew.F_Fab)
        # References live on the fab layer; the silkscreen carries hand-placed labels.
        r = fp.Reference()
        r.SetLayer(pcbnew.B_Fab if side == "B" else pcbnew.F_Fab)
        r.SetTextSize(pcbnew.VECTOR2I(MM(0.6), MM(0.6)))
        r.SetTextThickness(MM(0.1))
        for p in fp.Pads():
            nm = c["nets"].get(p.GetNumber())
            if nm:
                p.SetNet(net[nm])
            elif (ref, p.GetNumber()) in nc_net:
                ncn = pcbnew.NETINFO_ITEM(board, nc_net[(ref, p.GetNumber())])
                board.Add(ncn)
                p.SetNet(ncn)
        if c["dnp"] or c["sym"] == "MountingHole":
            fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        j = design.JLC.get(c["lcsc"])
        if j:
            # export_board.py: JLC rotation as given, and a footprint-local offset
            # rotated by the footprint orientation (it does not mirror for bottom
            # parts, so solve it from the world-space pad centroid instead).
            a = fp.GetOrientationDegrees()
            fp.SetField("JLC Rotation", f"{(a + j['rot']) % 360:g}")
            if j["origin"] == "centroid":
                pts = [p.GetPosition() for p in fp.Pads()]
                wx = mm(sum(p.x for p in pts) / len(pts) - fp.GetPosition().x)
                wy = mm(sum(p.y for p in pts) / len(pts) - fp.GetPosition().y)
                r = math.radians(a)
                dx = wx * math.cos(r) - wy * math.sin(r)
                dy = wx * math.sin(r) + wy * math.cos(r)
                fp.SetField("JLC Offset", f"{dx:.4f},{dy:.4f}")
            for f in fp.GetFields():
                if f.GetName().startswith("JLC "):
                    f.SetVisible(False)
                    f.SetLayer(pcbnew.B_Fab if side == "B" else pcbnew.F_Fab)
        fps[ref] = fp

    # Mating check: socket pads must sit exactly on the RP header pins.
    for ref, oy, ey in (("J1", layout.E1_ODD_Y, layout.E1_EVEN_Y), ("J2", layout.E2_ODD_Y, layout.E2_EVEN_Y)):
        p = pads_xy(fps[ref])
        for n in range(1, 27):
            want = layout.k(layout.hdr_x(n), oy if n % 2 else ey)
            got = p[str(n)]
            assert abs(got[0] - want[0]) < 0.005 and abs(got[1] - want[1]) < 0.005, (ref, n, got, want)

    # ---- outline
    poly = [layout.k(x, y) for x, y in layout.OUTLINE]
    for a, b in zip(poly, poly[1:] + poly[:1]):
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(vec(*a)); s.SetEnd(vec(*b)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1))
        board.Add(s)

    # ---- raster model for the router
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    W, H = max(xs) + 2, max(ys) + 2
    g = router.Grid(W, H, CU, edge_margin=0.3)
    import numpy as np
    ii, jj = np.mgrid[0:g.ny, 0:g.nx]
    px, py = jj * router.RES, ii * router.RES
    inside = np.zeros((g.ny, g.nx), bool)
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if y1 == y2:
            continue
        cross = ((y1 > py) != (y2 > py)) & (px < x1 + (py - y1) * (x2 - x1) / (y2 - y1))
        inside ^= cross
    for ln in CU:
        g.keep[ln] |= ~inside
    EDGE_M = 0.6        # 0.3 mm copper-to-edge plus the widest half-track and margin
    for a, b in zip(poly, poly[1:] + poly[:1]):
        for ln in CU:
            g.segment(ln, None, a, b, EDGE_M)
    for fp in fps.values():
        for p in fp.Pads():
            bb = p.GetBoundingBox()
            x0, y0 = mm(bb.GetX()), mm(bb.GetY())
            x1, y1 = x0 + mm(bb.GetWidth()), y0 + mm(bb.GetHeight())
            nc = p.GetNetCode() or -1
            for ln, lid in LAYER.items():
                if p.IsOnLayer(lid):
                    g.rect(ln, nc, x0, y0, x1, y1)
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                for ln in CU:
                    g.disk(ln, None, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + 0.3)

    tracks = {}
    lengths = {}

    def add_track(nm, layer, pts, w):
        for a, b in zip(pts, pts[1:]):
            if a == b:
                continue
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(vec(*a)); t.SetEnd(vec(*b)); t.SetWidth(MM(w))
            t.SetLayer(LAYER[layer]); t.SetNet(net[nm])
            board.Add(t)
            g.segment(layer, code[nm], a, b, w / 2)
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            lengths[nm] = lengths.get(nm, 0.0) + L
            m = max(1, int(L / 0.1))
            tracks.setdefault(nm, []).extend((layer, a[0] + (b[0] - a[0]) * q / m, a[1] + (b[1] - a[1]) * q / m)
                                             for q in range(m + 1))

    via_at = {}

    def add_via(nm, x, y):
        if any(math.hypot(x - a, y - b) < 0.6 for a, b in via_at.get(nm, [])):
            return
        via_at.setdefault(nm, []).append((x, y))
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(vec(x, y)); v.SetWidth(MM(VIA_D)); v.SetDrill(MM(VIA_DRILL))
        v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(net[nm])
        board.Add(v)
        for ln in CU:
            g.disk(ln, code[nm], x, y, VIA_D / 2)
            tracks.setdefault(nm, []).append((ln, x, y))

    def terminals(nm):
        out = []
        for ref, fp in fps.items():
            for p in fp.Pads():
                if p.GetNetname() == "/" + nm:
                    ls = [ln for ln, lid in LAYER.items() if p.IsOnLayer(lid)]
                    out.append((ref, p.GetNumber(), mm(p.GetPosition().x), mm(p.GetPosition().y), ls))
        return out

    failures = []

    def route_net(nm, w=W_SIG, layers=SIG, window=None, start=None, via_layers=CU):
        terms = terminals(nm)
        if start:
            terms.sort(key=lambda t: (t[0], t[1]) != start)
        if window is None:
            tx = [t[2] for t in terms]; ty = [t[3] for t in terms]
            window = (min(tx) - 12, min(ty) - 12, max(tx) + 12, max(ty) + 12)
        tree = list(tracks.get(nm, []))
        pending = list(terms)
        if not tree:
            t0 = pending.pop(0)
            tree = [(l, t0[2], t0[3]) for l in t0[4]]
        while pending:
            pending.sort(key=lambda t: min(math.hypot(t[2] - x, t[3] - y) for _, x, y in tree))
            t = pending.pop(0)
            if any(abs(t[2] - x) < 0.01 and abs(t[3] - y) < 0.01 for _, x, y in tree):
                continue
            starts = [(l, t[2], t[3]) for l in t[4] if l in layers]
            res = g.route(code[nm], starts, [p for p in tree if p[0] in layers], list(layers), w / 2, R_CLR,
                          VIA_D / 2, window, via_layers=via_layers)
            if not res:
                failures.append(f"{nm}: {t[0]}.{t[1]}")   # left out of the tree: nothing joins a stranded pad
                continue
            runs, vias = res
            for kk, (l, pts) in enumerate(runs):
                if kk == 0:
                    pts = [(t[2], t[3])] + pts[1:]
                if kk == len(runs) - 1:
                    ex, ey = pts[-1]
                    near = min((p for p in tree if p[0] == l), key=lambda p: math.hypot(p[1] - ex, p[2] - ey),
                               default=None)
                    if near and math.hypot(near[1] - ex, near[2] - ey) < 0.12:
                        pts = pts[:-1] + [(near[1], near[2])]
                if len(pts) > 1:
                    add_track(nm, l, pts, w)
            for x, y in vias:
                add_via(nm, x, y)
            tree += [(l, t[2], t[3]) for l in t[4]]

    # ---- E2 pass-through: deterministic parallel lanes, J2 pin n -> J4 pin n (same X)
    j2, j4 = pads_xy(fps["J2"]), pads_xy(fps["J4"])
    for pin in sorted(design.E2_PASS, key=int):
        nm = design.E2_PASS[pin]
        if nm == "GND":
            continue
        (xa, ya), (xb, yb) = j2[pin], j4[pin]
        assert abs(xa - xb) < 0.005
        w = W_SIG          # even +-5 V: the lanes pass between 2.54 mm pads
        xm = round(xa + 1.27, 4)
        if int(pin) % 2:
            # J2 outer row -> J4 upper (odd) row: up on F.Cu (In2 for pin 21, which runs
            # beside R5), stepping between J4's lower-row pads.
            ln = "In2.Cu" if pin == "21" else "F.Cu"
            yj = round(yb + 2.54 + 1.55, 4)          # below J4's lower row, then across to the gap
            add_track(nm, ln, [(xa, ya), (xa, yj), (xm, yj), (xm, yb + 1.27), (xb, yb)], w)
        else:
            # J2 inner row -> J4 lower (even) row: between J2's outer-row pads, up on In2
            add_track(nm, "In2.Cu", [(xa, ya), (xm, ya - 1.27), (xm, yb + 1.27), (xb, yb)], w)

    add_track("+3V3", "F.Cu", [pads_xy(fps["J1"])["1"], pads_xy(fps["J1"])["2"]], W_PWR)

    # ---- DIO0..DIO5: hand-routed and delay-matched in layout.py (E1 pin -> BNC pin).
    # 0.25 mm between the E1 pads, 50 ohm everywhere else.
    for i, r in layout.DIO_ROUTES.items():
        lp = pads_xy(fps[f"R{20 + i}"])
        for n, p in zip(("1", "2"), r["pads"]):
            q = layout.k(*p)
            assert abs(lp[n][0] - q[0]) < 0.005 and abs(lp[n][1] - q[1]) < 0.005, (f"R{20 + i}", n, lp[n], q)
        for suffix, ln, pts in r["runs"]:
            for a, b in zip(pts, pts[1:]):
                w = W_SIG if min(a[1], b[1]) >= layout.ESC_Y else W50
                add_track(f"DIO{i}_{suffix}", ln, [layout.k(*a), layout.k(*b)], w)
        for v in r["vias"]:                 # all on the E1 side of the link
            add_via(f"DIO{i}_P", *layout.k(*v))

    # ---- routing, most constrained first
    # LVDS pair, hand-routed: two parallel F.Cu lanes from the 0 ohm links down into
    # E2 pins 23/24. CLK_P runs between R4's pads (X 11.0); CLK_N between J2 pins 23
    # and 21 (X 12.145) and steps into pin 24 below pin 23.
    def P(ref, n):
        return pads_xy(fps[ref])[n]
    # The pair is length-matched U1 pin -> E2 pin: CLK_P is the shorter lane and gets
    # a bump toward -X between R7 and R5 (RP Y 57.0..57.6).
    for nm in ("OUT1_P", "OUT1_N"):
        route_net(nm, W_LVDS, ("F.Cu",))
    xp, xn = layout.k(11.0, 0)[0], layout.k(12.145, 0)[0]
    r3, r4, p23, p24 = P("R3", "2"), P("R4", "2"), P("J2", "23"), P("J2", "24")
    lane_p = [r3, (xp, r3[1] + (r3[0] - xp)), (xp, p23[1] - 0.9), p23]
    lane_n = [r4, (xn, r4[1] + (xn - r4[0])), (xn, p24[1] - 1.27), p24]
    plen = lambda pts: sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
    skew = (lengths["OUT1_N"] + plen(lane_n)) - (lengths["OUT1_P"] + plen(lane_p))
    assert 0 < skew < 3.0, skew
    (_, y0), (_, y1) = layout.k(0, 57.6), layout.k(0, 57.0)
    a = skew / 2
    lane_p = lane_p[:2] + [(xp, y0), (xp - a, y0), (xp - a, y1), (xp, y1)] + lane_p[2:]
    add_track("CLK_P", "F.Cu", lane_p, W_LVDS)
    add_track("CLK_N", "F.Cu", lane_n, W_LVDS)
    pair = (lengths["OUT1_P"] + plen(lane_p), lengths["OUT1_N"] + plen(lane_n))
    route_net("CLK_P", W_LVDS, ("F.Cu",))        # R5 joins its lane
    route_net("CLK_N", W_LVDS, ("F.Cu",))

    # B.Cu is the GND plane under the BNC bodies and the clock: DC nets may use it only
    # on the E2 side (RP Y > 48, X > 12.5), to cross J4's lane field. The keep-out
    # applies while they route, so vias elsewhere still pass through B.Cu.
    E2SIG = ("F.Cu", "In2.Cu", "B.Cu")

    def route_e2(nm, w, start=None):
        saved = g.keep["B.Cu"].copy()
        g.rect("B.Cu", None, 0, layout.OY - 48.0, W, H)
        g.rect("B.Cu", None, 0, 0, layout.OX + 12.5, H)
        # Vias may still land in the B.Cu keep-out: B.Cu is the GND plane there.
        route_net(nm, w, E2SIG, start=start, via_layers=("F.Cu", "In1.Cu", "In2.Cu"))
        g.keep["B.Cu"] = saved

    # Supply first, growing outward from the buffer's V+ pin, then its input network.
    route_e2("+3V3C", 0.3, start=("U1", "2"))    # 26 mA; 0.3 mm escapes the 0.65 mm-pitch MSOP
    for nm in ("IN_P", "IN_N", "IN_N_T"):
        route_net(nm, W_SIG, ("F.Cu",))
    route_net("REF_IN", W50, SIG)
    for nm in ("FILTA", "FILTB", "SD2"):
        route_net(nm, W_SIG, SIG)
    route_e2("+5V", W_PWR)
    route_e2("CLK_SEL", W_SIG)

    # ---- GND: a via beside every SMD GND pad into In1/B.Cu, then stitching
    # ---- silkscreen (before the GND vias, which keep out from under the text)
    texts = []
    def silk(x, y, size, txt, layer=pcbnew.F_SilkS, just=pcbnew.GR_TEXT_H_ALIGN_CENTER, angle=0):
        t = pcbnew.PCB_TEXT(board)
        t.SetText(txt)
        t.SetPosition(vec(*layout.k(x, y)))
        t.SetLayer(layer)
        size = max(size, SILK_H)
        t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
        t.SetTextThickness(MM(max(SILK_W, size * 0.15)))
        t.SetHorizJustify(just)
        t.SetTextAngleDegrees(angle)
        board.Add(t)
        texts.append(t)

    def silk_line(a, b, w=SILK_W):
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(vec(*layout.k(*a))); s.SetEnd(vec(*layout.k(*b)))
        s.SetLayer(pcbnew.F_SilkS); s.SetWidth(MM(w))
        board.Add(s)

    for ref in layout.BNC_ORDER:
        X = layout.PLACE[ref][0]
        silk(X, -11.0, 1.0, layout.BNC_LABEL[ref])
    # Fan seat: a note on the E2 rail (FAN_SEAT in layout.py gives the outline).
    silk(32.0, 49.2, 1.0, "60 mm FAN SEAT (GLUE ON BOTH RAILS)")
    silk(70.0, 67.5, 1.0, "RP 65-16 TI CLOCK/DIO BREAKOUT")
    silk(70.0, 65.7, 1.0, f"REV {design.REV}  {design.SILK_DATE}  O. GRASDIJK")   # under the title
    jx, jy = layout.PLACE["JP1"][0], layout.PLACE["JP1"][1] + 2.54 + 2.05
    silk(jx, jy, 1.0, "H")                        # column 1-2 = +3V3C
    silk(jx + 2.54, jy, 1.0, "FILT")              # row 1-3-5 FILTA (lower), 2-4-6 FILTB (upper)
    silk(jx + 5.08, jy, 1.0, "L")
    # No "A"/"B" letters beside the rows: at JLC's 1.0 mm minimum they don't fit between
    # JP1 and R9 (1.99 mm from JP1's silkscreen to J4's courtyard, R9 alone needs 1.55 mm).
    # The legend names the rows by JP1's pin-1 mark instead: row A = pins 1-3-5 (FILTA).
    # Filter legend up the left bridge, beside JP1 (LTC6957 datasheet Table 1, input
    # bandwidth by FILTA/FILTB). Rotated text: the first line is the leftmost.
    # Three lines at a 1.6 mm pitch: 1.0 mm text needs that to stay apart, and the
    # bridge (X -3..2.5) has room for no more.
    legend = ["JP1 ROW A = PIN-1 ROW; SHUNT A, B TO H OR L",
              "A=H B=H: 50 MHz BW (10 MHz SINE, AS SHIPPED)",
              "A=L B=H 160, A=H B=L 500, A=L B=L 1200 MHz"]
    for n, line in enumerate(legend):
        silk(-2.9 + 1.6 * n, 12.5, 1.0, line, just=pcbnew.GR_TEXT_H_ALIGN_LEFT, angle=90)
    silk(layout.PLACE["J12"][0] + 1.27, 64.1, 1.0, "CLK_SEL")
    silk(layout.PLACE["J12"][0] + 1.27, 58.7, 1.0, "ON=EXT")
    silk(layout.PLACE["J13"][0] + 1.0, 64.6, 1.0, "FAN 5V")
    silk(layout.PLACE["J4"][0] + 1.7, layout.PLACE["J4"][1], 1.0, "<- 1  E2 PASS-THROUGH (23/24 NC)",
         just=pcbnew.GR_TEXT_H_ALIGN_LEFT)

    text_boxes = []
    for t in texts:
        bb = t.GetBoundingBox()
        text_boxes.append((mm(bb.GetX()) - 0.5, mm(bb.GetY()) - 0.5, mm(bb.GetRight()) + 0.5, mm(bb.GetBottom()) + 0.5))
    holes = [(mm(p.GetPosition().x), mm(p.GetPosition().y), mm(p.GetDrillSize().x) / 2)
             for fp in fps.values() for p in fp.Pads() if p.GetDrillSize().x > 0]

    def via_free(x, y):
        i, j = g.ij(x, y)
        r = int(math.ceil((VIA_D / 2 + R_CLR) / router.RES))
        if not (r <= i < g.ny - r and r <= j < g.nx - r):
            return False
        for ln in CU:
            o = g.own[ln][i - r:i + r + 1, j - r:j + r + 1]
            kp = g.keep[ln][i - r:i + r + 1, j - r:j + r + 1]
            if kp.any() or ((o != 0) & (o != code["GND"])).any():
                return False
        if any(math.hypot(x - hx, y - hy) < hr + VIA_DRILL / 2 + 0.5 for hx, hy, hr in holes):
            return False
        if any(a <= x <= c and b <= y <= d for a, b, c, d in text_boxes):
            return False
        return all(math.hypot(x - a, y - b) >= 1.0 for a, b in via_at.get("GND", []))

    for ref, fp in fps.items():
        for p in fp.Pads():
            if p.GetNetname() != "/GND" or p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD:
                continue
            x, y = mm(p.GetPosition().x), mm(p.GetPosition().y)
            done = False
            for r in (0.9, 1.1, 1.4, 1.8):
                for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1), (0.7, 0.7), (-0.7, 0.7), (0.7, -0.7), (-0.7, -0.7)):
                    vx, vy = round(x + dx * r, 3), round(y + dy * r, 3)
                    if via_free(vx, vy):
                        add_via("GND", vx, vy)      # joined to the pad by the F.Cu GND pour
                        done = True
                        break
                if done:
                    break
            if not done:
                print(f"  note: no room for a GND via at {ref}.{p.GetNumber()} (pour only; DRC checks it)")
    stitch = 0
    x0, y0 = min(xs), min(ys)
    for gy in np.arange(y0 + 1.0, max(ys), 3.0):
        for gx in np.arange(x0 + 1.0, max(xs), 3.0):
            gx, gy = round(float(gx), 2), round(float(gy), 2)
            if poly_contains(poly, gx, gy) and via_free(gx, gy):
                add_via("GND", gx, gy)
                stitch += 1
    # Extra stitching along the 50 ohm and LVDS routes keeps their return path short.
    print(f"  GND stitching vias: {stitch}")

    # ---- zones: GND on every layer
    for ln in CU:
        z = pcbnew.ZONE(board)
        z.SetLayer(LAYER[ln])
        z.SetNet(net["GND"])
        z.SetLocalClearance(MM(0.25))
        z.SetMinThickness(MM(0.2))
        # Solid pad connections: thermal spokes starve between the dense 2.54 mm rows.
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
        ol = z.Outline()
        ol.NewOutline()
        for x, y in poly:
            ol.Append(MM(x), MM(y))
        board.Add(z)

    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    board.BuildListOfNets()
    pcbnew.SaveBoard(out_path, board)
    board = pcbnew.LoadBoard(out_path)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(out_path, board)
    print(f"wrote {out_path}: {len(fps)} footprints")
    for nm in sorted(lengths):
        if nm.startswith(("REF", "CLK", "OUT1")):
            print(f"  {nm:10s} {lengths[nm]:7.2f} mm")
    print(f"  LVDS pair U1 -> E2: P {pair[0]:.3f} mm, N {pair[1]:.3f} mm")
    for i, r in layout.DIO_ROUTES.items():
        print(f"  DIO{i} E1 pin -> BNC {r['length']:6.1f} mm  {r['delay']:6.1f} ps  ({r['legs']} legs)")
    if failures:
        print("ROUTING FAILURES:")
        for f in failures:
            print("  ", f)
        raise SystemExit(1)


if __name__ == "__main__":
    build(sys.argv[1])

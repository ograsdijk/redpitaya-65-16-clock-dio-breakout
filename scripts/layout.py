"""Board geometry and placement, in Red Pitaya coordinates.

RP coordinates (mm, top view, +Y up): origin = the RP's M3 hole at the RF-SMA
end of the E1 edge, +X along the E1 edge toward Ethernet, +Y toward E2. All RP
features come from schematic V1r3 sheets 12 and 14 (see REQUIREMENTS.md).
KiCad coordinates are y-down: kx = OX + X, ky = OY - Y.
"""
OX, OY = 20.0, 80.0


def k(x, y):
    return (round(OX + x, 4), round(OY - y, 4))


# ---- board outline: C-frame around the heatsink ------------------------------
#   E1/BNC strip  Y -14.5..5.9. BNC body front faces at Y -14; the board runs 0.5 mm
#                 past them so the front shell pads keep 0.3 mm from the edge (shim the panel)
#   left bridge   X -4..3.3 over the LV/HV jumpers
#   E2 rail       Y 48.1..57 up to X 52.7 (S1 USB-C starts at 53.7)
#   overhang      Y 57..73 beyond the RP's E2 edge, out to X 88; tab down to Y 50
#                 at X 80..88 for the H4 standoff (S2 USB-C ends at 78.0)
#   E1 strip inner edge drops to Y 2.4 past X 64.5 (Ethernet jack from Y 3.0)
OUTLINE = [(-14, -14.5), (104, -14.5), (104, 2.4), (64.5, 2.4), (64.5, 5.9), (3.3, 5.9),
           (3.3, 48.1), (52.7, 48.1), (52.7, 57.0), (80.0, 57.0), (80.0, 50.0), (88.0, 50.0),
           (88.0, 73.0), (-4.0, 73.0), (-4.0, 1.5), (-14, 1.5)]

# Heatsink and the 60 x 60 mm glue-on fan seat centred on it.
HEATSINK = (3.9, 6.5, 59.1, 47.5)
FAN_SEAT = (1.5, -3.0, 61.5, 57.0)

# ---- BNC row (bottom side, barrels toward -Y) --------------------------------
BNC_Y = -9.0                  # body rear face at -4.0: 1 mm off the RP's E1 edge (-3.0)
BNC_PITCH = 17.78             # 13.95 mm AF nuts, 16.1 mm across corners
BNC_X0 = -8.4
# Left to right from the front: 10 MHz, then the DIOs in E1 header order (user,
# 2026-10-27): DIO5 .. DIO0, as they sit on the header seen from the panel side.
BNC_ORDER = ["J5", "J11", "J10", "J9", "J8", "J7", "J6"]
BNC_LABEL = {"J5": "10MHz", "J6": "DIO0", "J7": "DIO1", "J8": "DIO2", "J9": "DIO3", "J10": "DIO4",
             "J11": "DIO5"}

# E1/E2 pin positions on the RP (sheet 12 vector drawing): pin n of either header
E1_ODD_Y, E1_EVEN_Y = 2.870, 0.330
E2_ODD_Y, E2_EVEN_Y = 53.675, 51.135


def hdr_x(pin):
    return round(38.815 - 2.54 * ((int(pin) - 1) // 2), 4)


# ref: (X, Y, rot, side). Sockets and BNCs are placed by pin search in gen_pcb.py;
# their entries give the target position of pin 1.
PLACE = {
    "J1": (hdr_x(1), E1_ODD_Y, None, "B"),
    "J2": (hdr_x(1), E2_ODD_Y, None, "B"),
    "H1": (0.0, 0.0, 0, "F"), "H2": (84.0, 0.0, 0, "F"),
    "H3": (0.0, 54.0, 0, "F"), "H4": (84.0, 54.0, 0, "F"),
    # LTC6957-2 and its parts, on the overhang beyond the RP's E2 edge (X < 15.6:
    # J4's lanes start at X 15.96)
    "U1": (6.0, 62.0, 0, "F"),
    "C1": (1.0, 61.85, 0, "F"), "R1": (-1.9, 62.25, 90, "F"),
    "C2": (1.0, 60.1, 180, "F"), "R2": (-1.9, 59.2, 90, "F"),
    "C5": (1.6, 65.05, 180, "F"),
    # FILTA/FILTB header above the buffer: row 1-3-5 at Y 67.7, row 2-4-6 at Y 70.24
    "JP1": (-2.0, 67.7, 90, "F"), "R9": (5.8, 68.9, 90, "F"), "R10": (5.2, 58.8, 0, "F"),
    "C4": (9.9, 65.15, 0, "F"), "C3": (13.6, 65.15, 0, "F"),
    "R3": (11.0, 63.2, 0, "F"), "R4": (11.0, 61.6, 0, "F"),
    # R5 (100 ohm) straddles the hand-routed pair: CLK_P lane X 11.0, CLK_N lane X 12.145
    "R5": (11.57, 56.0, 0, "F"),
    "R7": (8.4, 58.8, 0, "F"),
    # E2 pass-through directly above J2, same pin X. A header on the top side has
    # its even row below the odd row here: odd row Y 71.1, even row Y 68.56.
    "J4": (hdr_x(1), 71.1, 270, "F"),
    # LDO on the right overhang with the fan connector (both on +5 V)
    "U2": (75.0, 61.4, 0, "F"), "C7": (71.4, 61.4, 90, "F"), "C8": (78.6, 61.4, 90, "F"),
    # CLK_SEL jumper and the fan connector on the right overhang, clear of the lane field
    "J13": (44.0, 61.4, 0, "F"), "J12": (51.0, 61.4, 90, "F"),
}
for n, ref in enumerate(BNC_ORDER):
    PLACE[ref] = (round(BNC_X0 + n * BNC_PITCH, 4), BNC_Y, None, "B")


# ---- DIO0..DIO5: hand-routed, delay-matched E1 pin -> BNC centre pin ----------
# All on F.Cu over the solid In1 GND: each net leaves its E1 pin between the
# even-row pads, runs on a lane in the band between the E1 pads and the BNC shell
# tops, and finishes with a serpentine in the gap left of its BNC that runs into
# the centre pin along the BNC axis. DIO0 (farthest BNC) has no serpentine and sets
# the target. With one layer, delay matching is length matching; PS_MM still
# carries both layers' rates (eps_eff 3.4 F.Cu microstrip under mask, 4.5 In2) for
# any route that changes layer.
PS_MM = {"F.Cu": 3.336 * 3.4 ** 0.5, "In2.Cu": 3.336 * 4.5 ** 0.5}
VIA_MM = 1.3
LEG_S = 1.0          # minimum serpentine leg pitch: 0.64 mm gap at 0.36 mm
Y_LO = -13.6         # lowest serpentine leg end (board edge -14.5)
LINK_PAD = 0.825     # 0603 pad offset from the link centre
GAP_IN = 5.65        # leg X limit from a BNC axis: shell pad 4 + 1.2, clearance, half track
# Lanes between the E1 pads (bottom edge -0.52) and the shell tops (-3.8), 0.75 mm
# pitch; LANE[4] is DIO5's lower run past the H1 hole (edge at -1.6).
LANE = {0: -1.05, 1: -1.8, 2: -2.55, 3: -3.3, 4: -2.6}
LANE_S = 0.75       # lane pitch; also how far legs stay below a lane that crosses their gap
SELF_CLR = 0.6      # minimum centre spacing between non-adjacent segments of one route
ESC_Y = -0.6         # below this the escapes leave the E1 pad field and widen to 50 ohm


def _bnc_x(i):
    return PLACE[f"J{6 + i}"][0]


def _serpentine(serp, n, t):
    """n legs from serp["start"] toward serp["x_far"]; leg 0 goes serp["first"]; the
    last leg stops on the BNC axis. t in [0, 1] stretches the legs from their minimum
    (just past the axis, or the band floor serp["yb"]) to the full area; an upward
    first leg also grows from the start height. t in [-1, 0) instead lowers the tops
    of the later legs toward the axis (legs at their minimum depth), which closes the
    step between n and n + 1 legs."""
    (x0, y0), x_far, first = serp["start"], serp["x_far"], serp["first"]
    yb0, yb1 = serp.get("yb", (BNC_Y - 0.6, Y_LO))
    y_bot = yb0 + max(t, 0) * (yb1 - yb0)
    y_top = serp["y_top"] if first == "down" else y0 + max(t, 0) * (serp["y_top"] - y0)
    if t < 0 and first == "down":
        y_top += -t * (BNC_Y + 0.6 - y_top)
    xs = [x0] if n == 1 else [x0 + (x_far - x0) * k / (n - 1) for k in range(n)]
    pts, y, d = [(x0, y0)], y0, first
    for k, x in enumerate(xs):
        if k:
            pts.append((x, y))
        y = BNC_Y if k == n - 1 else (y_bot if d == "down" else y_top)
        pts.append((x, y))
        d = "up" if d == "down" else "down"
    return [(round(a, 4), round(b, 4)) for a, b in pts]


def _delay(runs, nvias):
    t = VIA_MM * nvias * PS_MM["In2.Cu"]
    for ln, pts in runs:
        t += PS_MM[ln] * _len(pts)
    return t


def _len(pts):
    return sum(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5 for a, b in zip(pts, pts[1:]))


def _dio_spec(i):
    """Fixed part (runs, vias) and serpentine parameters for DIO i.

    Header order on the panel makes the routes planar: DIO0..DIO3 run right on
    nested lanes (DIO0 on top, farthest), each turning down into a serpentine in
    the gap left of its BNC; DIO4 and DIO5 run left the same way, DIO5 on top."""
    xp = hdr_x(3 + 2 * i)
    pin, e = (xp, E1_ODD_Y), (round(xp - 1.27, 4), round(E1_ODD_Y - 1.27, 4))
    ex = e[0]
    xb = _bnc_x(i)
    x0 = round(xb - BNC_PITCH + GAP_IN, 4)      # left edge of the gap left of the BNC
    xf = round(xb - GAP_IN, 4)                   # right edge of that gap
    esc = [pin, e, (ex, ESC_Y)]
    if i == 0:
        # Top lane to the farthest BNC and straight down onto it: sets the target.
        # Past the DIO1 gap it steps down to LANE[4] to clear the H2 hole at (84, 0).
        xd = round(_bnc_x(1) - GAP_IN + 1.15, 4)
        dy = LANE[0] - LANE[4]
        runs = [("F.Cu", esc + [(ex, LANE[0]), (xd, LANE[0]), (round(xd + dy, 4), LANE[4]),
                                (xb, LANE[4])])]
        serp = dict(start=(xb, LANE[4]), x_far=xb, y_top=LANE[4], first="down")
    elif i <= 3:
        # Nested lanes: each sits below the ones that start right of it and run farther.
        runs = [("F.Cu", esc + [(ex, LANE[i]), (x0, LANE[i])])]
        serp = dict(start=(x0, LANE[i]), x_far=xf, y_top=LANE[i], first="down")
    elif i == 4:
        # Left under the DIO5 lane to the gap left of its BNC (the one under the E1
        # socket). The lane crosses the top of its own gap to reach leg 0 at the far
        # side, so the legs stay a lane pitch below it.
        runs = [("F.Cu", esc + [(ex, LANE[1]), (x0, LANE[1])])]
        serp = dict(start=(x0, LANE[1]), x_far=xf, y_top=LANE[1] - LANE_S, first="down")
    else:
        # Top lane left past the DIO4 gap, then down to LANE[4] to clear the H1
        # standoff hole at (0, 0) on the way to the gap left of its BNC.
        xd = round(_bnc_x(4) - BNC_PITCH + GAP_IN - 0.45, 4)
        dy = LANE[0] - LANE[4]
        # Like DIO4, the lane crosses the top of its own gap: legs a lane pitch below.
        runs = [("F.Cu", esc + [(ex, LANE[0]), (xd, LANE[0]), (round(xd - dy, 4), LANE[4]),
                                (x0, LANE[4])])]
        serp = dict(start=(x0, LANE[4]), x_far=xf, y_top=LANE[4] - LANE_S, first="down")
    return runs, [], serp


def _dio_build(i, n, t):
    runs, vias, serp = _dio_spec(i)
    runs = [(ln, list(p)) for ln, p in runs]
    pts = _serpentine(serp, n, t)
    if pts[-1] != (_bnc_x(i), BNC_Y):
        pts.append((_bnc_x(i), BNC_Y))
    runs.append(("F.Cu", pts))
    return runs, vias


def _dio_delay(i, n, t):
    runs, vias = _dio_build(i, n, t)
    return _delay(runs, len(vias))


def _dio_solve():
    """Target = the slowest minimal route; every other net gets the fewest legs that
    reach it and the leg stretch that hits it exactly."""
    nmin = {i: _dio_spec(i)[2].get("nmin", 1) for i in range(6)}
    base = {i: _dio_delay(i, nmin[i], 0.0) for i in range(6)}
    target = max(base.values())
    out = {}
    for i in range(6):
        serp = _dio_spec(i)[2]
        if base[i] >= target - 1e-9:
            out[i] = (nmin[i], 0.0)
            continue
        nmax = int(abs(serp["start"][0] - serp["x_far"]) / LEG_S) + 1
        for n in range(max(2, nmin[i]), nmax + 1):
            if _dio_delay(i, n, 1.0) < target:
                continue
            lo, hi = -1.0, 1.0
            if _dio_delay(i, n, lo) > target:
                raise SystemExit(f"DIO{i}: {n} legs overshoot {target:.0f} ps")
            for _ in range(60):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if _dio_delay(i, n, mid) < target else (lo, mid)
            out[i] = (n, (lo + hi) / 2)
            break
        else:
            raise SystemExit(f"DIO{i}: serpentine too small for {target:.0f} ps "
                             f"({_dio_delay(i, nmax, 1.0):.0f} ps max)")
    return target, out


LINK_OFF = 3.3       # link centre from the BNC axis on a run along the axis


def _link_on(pts, xb):
    """0 ohm link on the last segment, which runs into the centre pin: along the axis
    (centred LINK_OFF from it, between the shell pads) or down onto it (centred on the
    drop). rot puts pad 1, the E1 side, toward the start of the segment. Returns the
    link (x, y, rot) and the run direction (+1 toward lower X / lower Y)."""
    a, b = pts[-2], pts[-1]
    if abs(a[1] - b[1]) < 1e-6:
        s = 1 if a[0] > b[0] else -1
        return (round(xb + s * LINK_OFF, 4), b[1], 180 if s > 0 else 0), (s, 0)
    s = 1 if a[1] > b[1] else -1
    assert abs(a[1] - b[1]) >= 2 * LINK_PAD + 2.0, "drop too short for the link"
    return (b[0], round((a[1] + b[1]) / 2, 4), 270 if s > 0 else 90), (0, s)


def _seg_dist(a, b, c, d):
    """Distance between segments ab and cd (0 if they cross)."""
    def pd(p, q, r):
        qx, qy, rx, ry = r[0] - q[0], r[1] - q[1], p[0] - q[0], p[1] - q[1]
        L = qx * qx + qy * qy
        u = 0.0 if L == 0 else max(0.0, min(1.0, (rx * qx + ry * qy) / L))
        return ((rx - u * qx) ** 2 + (ry - u * qy) ** 2) ** 0.5

    def side(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    if side(a, b, c) * side(a, b, d) < 0 and side(c, d, a) * side(c, d, b) < 0:
        return 0.0
    return min(pd(a, c, d), pd(b, c, d), pd(c, a, b), pd(d, a, b))


def _self_check(i, runs):
    """A route must not touch or loop back onto itself (DRC cannot see this: one net)."""
    for ln in {l for l, _ in runs}:
        pts = [p for l, ps in runs if l == ln for p in ps]
        segs = [(a, b) for a, b in zip(pts, pts[1:]) if a != b]
        for j in range(len(segs)):
            for k in range(j + 2, len(segs)):
                # Segments joined by a short piece are a corner, not a loop.
                if _len([segs[j][1]] + [q for _, q in segs[j + 1:k]]) < 1.0:
                    continue
                d = _seg_dist(*segs[j], *segs[k])
                if d < SELF_CLR:
                    raise SystemExit(f"DIO{i}: segments {segs[j]} and {segs[k]} are {d:.2f} mm apart")


def _dio_routes():
    target, sol = _dio_solve()
    routes = {}
    for i in range(6):
        runs, vias = _dio_build(i, *sol[i])
        _self_check(i, runs)
        ln, pts = runs[-1]
        (lx, ly, rot), (dx, dy) = _link_on(pts, _bnc_x(i))
        p1 = (round(lx + dx * LINK_PAD, 4), round(ly + dy * LINK_PAD, 4))
        p2 = (round(lx - dx * LINK_PAD, 4), round(ly - dy * LINK_PAD, 4))
        split = ([("P", l, p) for l, p in runs[:-1]]
                 + [("P", ln, pts[:-1] + [p1]), ("BNC", ln, [p2, pts[-1]])])
        routes[i] = dict(runs=split, vias=vias, link=(lx, ly, rot), pads=(p1, p2),
                         delay=_delay(runs, len(vias)), length=sum(_len(p) for _, p in runs),
                         legs=sol[i][0])
    return target, routes


DIO_TARGET_PS, DIO_ROUTES = _dio_routes()
for _i, _r in DIO_ROUTES.items():
    PLACE[f"R{20 + _i}"] = (_r["link"][0], _r["link"][1], _r["link"][2], "F")

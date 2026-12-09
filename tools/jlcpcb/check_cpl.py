"""Check a JLC CPL against exact catalog pad centers and holes and a KiCad board."""

import argparse
import csv
import json
from math import cos, hypot, radians, sin
from pathlib import Path

import pcbnew


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def catalog_to_board(px, py, x, y, angle, side):
    """Board position (aux-origin mm, Y down) of a catalog point placed at x, y."""
    dx, dy = px*cos(angle) + py*sin(angle), -px*sin(angle) + py*cos(angle)
    if side == "Bottom":
        dx = -dx
    return x + dx, y + dy


def missing_holes(vendor_holes, board_holes, x, y, angle, side, tolerance):
    """Vendor holes (catalog [x, y, diameter]) with no board hole at their position.

    A board hole matches when its centre is within tolerance and its smallest drill
    dimension is at least the vendor diameter less the tolerance. Returns
    [(board_x, board_y, diameter), ...] in aux-origin mm, Y down.
    """
    missing = []
    for hx, hy, diameter in vendor_holes:
        bx, by = catalog_to_board(hx, hy, x, y, angle, side)
        if not any(hypot(cx-bx, cy-by) <= tolerance and drill >= diameter - tolerance
                   for cx, cy, drill in board_holes):
            missing.append((bx, by, diameter))
    return missing


def footprint_holes(footprint, origin):
    """Every NPTH or drilled pad of a footprint as (x, y, smallest drill) in mm."""
    holes = []
    for pad in footprint.Pads():
        drill = pad.GetDrillSize()
        if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH or min(drill.x, drill.y) > 0:
            holes.append((pcbnew.ToMM(pad.GetPosition().x - origin.x),
                          pcbnew.ToMM(pad.GetPosition().y - origin.y),
                          pcbnew.ToMM(min(drill.x, drill.y))))
    return holes


def check(board_path, bom_path, cpl_path, alignment_path, tolerance):
    catalog = json.loads(alignment_path.read_text(encoding="utf-8"))
    models, hole_models = {}, dict(catalog.get("holes_by_code", {}))
    for code, model in catalog["pads_by_code"].items():
        if isinstance(model.get("pads"), dict):   # easyeda_pads.py entry
            hole_models.setdefault(code, model.get("holes", []))
            model = model["pads"]
        models[code] = model
    pin_maps = catalog.get("assembly_pad_maps", {})
    board = pcbnew.LoadBoard(str(board_path.resolve()))
    origin = board.GetDesignSettings().GetAuxOrigin()
    ids = {
        ref.strip(): row["LCSC Part #"]
        for row in read_csv(bom_path)
        for ref in row["Designator"].split(",")
    }
    placements = read_csv(cpl_path)
    refs = [row["Designator"] for row in placements]
    errors = []
    if len(refs) != len(set(refs)) or set(refs) != ids.keys():
        errors.append("BOM and CPL references differ or contain duplicate placements")
    if pin_maps.keys() - ids.keys():
        errors.append("Assembly pad map references a component outside the BOM")
    checked, pending = {}, {}
    for row in placements:
        ref = row["Designator"]
        code = ids.get(ref)
        if code is None:
            continue
        model = models.get(code)
        if model is None:
            pending[ref] = code
            continue
        footprint = board.FindFootprintByReference(ref)
        if footprint is None:
            errors.append(f"{ref}: not on the PCB")
            continue
        side = "Bottom" if footprint.IsFlipped() else "Top"
        if row["Layer"] != side:
            errors.append(f"{ref}: expected {side}, got {row['Layer']}")
            continue
        pads = {
            pad.GetNumber(): (pcbnew.ToMM(pad.GetPosition().x - origin.x),
                              pcbnew.ToMM(pad.GetPosition().y - origin.y))
            for pad in footprint.Pads() if pad.GetNumber()
        }
        if not pads or pads.keys() != model.keys():
            errors.append(f"{ref}: numbered pads differ ({sorted(pads)} vs {sorted(model)})")
            continue
        pin_map = pin_maps.get(ref)
        mapping = None
        if pin_map is not None:
            mapping = pin_map["catalog_to_board"]
            if (pin_map["lcsc"] != code or mapping.keys() != model.keys()
                    or set(mapping.values()) != pads.keys() or not pin_map.get("reason")):
                errors.append(f"{ref}: invalid assembly pad map for {code}")
                continue
        angle = radians(float(row["Rotation"]))
        x, y = float(row["Mid X"]), -float(row["Mid Y"])
        errors_mm = []
        for number, (px, py) in model.items():
            cx, cy = catalog_to_board(px, py, x, y, angle, side)
            bx, by = pads[mapping[number] if mapping is not None else number]
            errors_mm.append(hypot(bx-cx, by-cy))
        maximum = max(errors_mm)
        checked[ref] = {"part": code, "max_pad_error_mm": round(maximum, 4)}
        vendor_holes = hole_models.get(code, [])
        if vendor_holes:
            checked[ref]["vendor_holes"] = len(vendor_holes)
            for hx, hy, diameter in missing_holes(vendor_holes, footprint_holes(footprint, origin),
                                                  x, y, angle, side, tolerance):
                errors.append(f"{ref} ({code}): vendor hole dia {diameter:.2f} mm at "
                              f"X={hx:.3f}, Y={-hy:.3f} mm (CPL frame) has no hole in the PCB footprint")
        if mapping is not None:
            checked[ref]["assembly_pad_map"] = mapping
            checked[ref]["assembly_pad_map_reason"] = pin_map["reason"]
        if maximum > tolerance:
            errors.append(f"{ref} ({code}): pad offsets exceed tolerance ({maximum:.3f} mm)")
    unlisted = pending.keys() - set(catalog.get("review_in_jlc_preview", []))
    if unlisted:
        errors.append(f"Missing catalog pad data for {', '.join(sorted(unlisted))}")
    if not checked:
        errors.append("No placements were checked")
    return {"checked": checked, "preview_review": pending, "errors": errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("board", "bom", "cpl", "alignment"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--tolerance-mm", type=float, default=.30)
    parser.add_argument("--allow-listed-preview", action="store_true")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    if args.tolerance_mm <= 0:
        parser.error("pad tolerance must be positive")
    report = check(args.board, args.bom, args.cpl, args.alignment, args.tolerance_mm)
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Compared {len(report['checked'])} placements with catalog pad and hole positions.")
    if report["preview_review"]:
        print("Check in JLC preview:", ", ".join(sorted(report["preview_review"])))
    for error in report["errors"]:
        print(error)
    return bool(report["errors"] or (report["preview_review"] and not args.allow_listed_preview))


if __name__ == "__main__":
    raise SystemExit(main())

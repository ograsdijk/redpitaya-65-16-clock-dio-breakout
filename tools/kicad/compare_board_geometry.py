"""Compare fabrication-relevant PCB geometry while ignoring metadata fields."""
import argparse
import json
from pathlib import Path
import pcbnew as p


def xy(v): return (v.x,v.y)


def snapshot(path):
    board=p.LoadBoard(str(path))
    footprints={}
    for fp in board.GetFootprints():
        pads=[]
        for pad in fp.Pads():
            pads.append((pad.GetNumber(),xy(pad.GetPosition()),xy(pad.GetSize()),
                         xy(pad.GetDrillSize()),pad.GetShape(),pad.GetLayerSet().FmtHex(),
                         pad.GetOrientation().AsTenthsOfADegree(),pad.GetNetname()))
        footprints[fp.GetReference()]={
            'position':xy(fp.GetPosition()),
            'orientation':fp.GetOrientation().AsTenthsOfADegree(),
            'flipped':fp.IsFlipped(),'pads':sorted(pads),}
    tracks=[]
    for item in board.GetTracks():
        if isinstance(item,p.PCB_VIA):
            tracks.append(('via',xy(item.GetPosition()),item.GetWidth(item.TopLayer()),item.GetDrillValue(),
                           item.TopLayer(),item.BottomLayer(),item.GetNetname()))
        else:
            tracks.append(('track',xy(item.GetStart()),xy(item.GetEnd()),item.GetWidth(),
                           item.GetLayer(),item.GetNetname()))
    zones=[]
    for zone in board.Zones():
        box=zone.Outline().BBox()
        zones.append((zone.GetLayer(),zone.GetNetname(),
                      (box.GetX(),box.GetY(),box.GetWidth(),box.GetHeight()),
                      zone.Outline().OutlineCount()))
    edges=[]
    for item in board.GetDrawings():
        if item.GetLayer()!=p.Edge_Cuts: continue
        box=item.GetBoundingBox()
        edges.append((item.GetClass(),(box.GetX(),box.GetY(),box.GetWidth(),box.GetHeight()),item.GetWidth()))
    layers=[board.GetLayerName(i) for i in range(p.PCB_LAYER_ID_COUNT)
            if board.IsLayerEnabled(i)]
    return {'footprints':footprints,'tracks':sorted(tracks),'zones':sorted(zones),
            'edges':sorted(edges),'layers':layers,'thickness':board.GetDesignSettings().GetBoardThickness()}


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('before',type=Path)
    ap.add_argument('after',type=Path)
    ap.add_argument('--output',type=Path)
    a=ap.parse_args()
    before=snapshot(a.before)
    after=snapshot(a.after)
    passed=before==after
    report={'status':'PASS' if passed else 'FAIL','geometry_identical':passed,
            'before':str(a.before),'after':str(a.after)}
    if a.output: a.output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))
    if not passed: raise SystemExit(1)

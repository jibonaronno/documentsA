import sys, pcbnew, collections
b=pcbnew.LoadBoard(sys.argv[1]); mm=pcbnew.ToMM
tw=collections.Counter(); vias=collections.Counter()
for t in b.GetTracks():
    if t.GetClass()=="PCB_VIA": vias[(round(mm(t.GetWidth(pcbnew.F_Cu)),3),round(mm(t.GetDrillValue()),3))]+=1
    else: tw[round(mm(t.GetWidth()),3)]+=1
print("tracks by width",sorted(tw.items())); print("vias (dia,drill)",vias)
# pads
small=[];holes=collections.Counter();vip=[]
viaslist=[t for t in b.GetTracks() if t.GetClass()=="PCB_VIA"]
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetDrillSize().x>0:
            holes[(p.GetAttribute(),round(mm(p.GetDrillSize().x),2),round(mm(p.GetDrillSize().y),2),round(mm(p.GetSize(pcbnew.F_Cu).x),2))]+=1
        elif p.IsOnCopperLayer():
            s=p.GetSize(pcbnew.F_Cu)
            if min(mm(s.x),mm(s.y))<0.25: small.append((f.GetReference(),p.GetNumber(),round(mm(s.x),2),round(mm(s.y),2)))
    # via in pad
    for p in f.Pads():
        if p.GetDrillSize().x>0: continue
        for v in viaslist:
            if p.HitTest(v.GetPosition()) and (p.IsOnLayer(pcbnew.F_Cu) or p.IsOnLayer(pcbnew.B_Cu)):
                vip.append((f.GetReference(),p.GetNumber(),p.GetNetname()))
print("holes (attr,dx,dy,pad)",holes)
print("small smd pads",small[:40],len(small))
print("via-in-pad",len(vip),vip[:60])
fp_side=collections.Counter((f.GetLayer()==pcbnew.B_Cu, f.GetAttributes()&pcbnew.FP_THROUGH_HOLE!=0) for f in b.GetFootprints())
print("fps (bottom,TH):",fp_side)
for z in b.Zones(): print("zone",z.GetNetname(),[b.GetLayerName(l) for l in z.GetLayerSet().Seq()],mm(z.GetLocalClearance() or 0), mm(z.GetMinThickness()))

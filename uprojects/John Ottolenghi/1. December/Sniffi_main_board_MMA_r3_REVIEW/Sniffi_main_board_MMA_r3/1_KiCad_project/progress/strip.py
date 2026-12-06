import sys, re, pcbnew
brd, rpt = sys.argv[1], sys.argv[2]
mm=pcbnew.FromMM
pts=set()
blocks=open(rpt,encoding="utf-8").read().split("\n[")
for b in blocks:
    if "no via inside an SMD pad" in b:
        for m in re.finditer(r"@\(([\d.]+) mm, ([\d.]+) mm\): Via", b): pts.add((float(m[1]),float(m[2])))
# hole-to-hole pairs: one via of each pair
for p in [(68.85,13.0983),(58.9851,12.8874),(79.0283,10.7778),(43.4060,15.2267),(52.6219,15.6828),(80.0174,15.3725)]: pts.add(p)
b=pcbnew.LoadBoard(brd)
vias=[t for t in b.GetTracks() if t.GetClass()=="PCB_VIA"]
rm=[]
for v in vias:
    x,y=pcbnew.ToMM(v.GetPosition().x),pcbnew.ToMM(v.GetPosition().y)
    if any(abs(x-a)<0.002 and abs(y-c)<0.002 for a,c in pts): rm.append(v)
print("vias to remove",len(rm),"of",len(pts),"points")
nets=set()
alltr=list(b.GetTracks())
rmids=set(id(v) for v in rm)
alive=[t for t in alltr if id(t) not in rmids]
pads=[p for f in b.GetFootprints() for p in f.Pads()]
zones=list(b.Zones())
dead_all=[]
while True:
    tracks=[t for t in alive if t.GetClass()=="PCB_TRACK"]
    vs=[t for t in alive if t.GetClass()=="PCB_VIA"]
    dead=[]
    for t in tracks:
        L=t.GetLayer(); n=t.GetNetCode()
        for pt in (t.GetStart(),t.GetEnd()):
            ok=any(o is not t and o.GetLayer()==L and o.GetNetCode()==n and o.HitTest(pt,0) for o in tracks)               or any(v.GetNetCode()==n and v.HitTest(pt) for v in vs)               or any(p.GetNetCode()==n and p.IsOnLayer(L) and p.HitTest(pt) for p in pads)               or any(z.GetNetCode()==n and z.IsOnLayer(L) and z.HitTestFilledArea(L,pt) for z in zones)
            if not ok: dead.append(t); break
    if not dead: break
    ds=set(id(d) for d in dead); alive=[t for t in alive if id(t) not in ds]; dead_all+=dead
for x in rm+dead_all: nets.add(x.GetNetname())
print("tracks removed",len(dead_all))
print("nets touched",len(nets),sorted(nets))
for x in rm+dead_all: b.Remove(x)
b.Save(brd)

import sys,re,pcbnew
brd,rpt=sys.argv[1],sys.argv[2]
txt=open(rpt,encoding="utf-8").read().split("\n[")
pts=[]
for blk in txt:
    if blk.startswith("track_dangling"):
        m=re.search(r"@\(([-\d.]+) mm, ([-\d.]+) mm\): (Track|Arc) \[([^\]]*)\] on (\S+)",blk)
        if m: pts.append((float(m[1]),float(m[2]),m[4],m[5].rstrip(",")))
b=pcbnew.LoadBoard(brd)
rm=[]
for t in list(b.GetTracks()):
    if t.GetClass()=="PCB_VIA": continue
    for x,y,n,l in pts:
        if t.GetNetname()==n and b.GetLayerName(t.GetLayer())==l:
            P=pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
            if t.HitTest(P,pcbnew.FromMM(0.01)):
                rm.append(t);break
vp=[]
for blk in txt:
    if blk.startswith("via_dangling"):
        m=re.search(r"@\(([-\d.]+) mm, ([-\d.]+) mm\): Via",blk)
        if m: vp.append((float(m[1]),float(m[2])))
for t in list(b.GetTracks()):
    if t.GetClass()=="PCB_VIA":
        x,y=pcbnew.ToMM(t.GetPosition().x),pcbnew.ToMM(t.GetPosition().y)
        if any(abs(x-a)<0.002 and abs(y-c)<0.002 for a,c in vp): rm.append(t)
print("dangling reported",len(pts),"removed",len(rm))
for t in rm: b.Remove(t)
b.Save(brd)

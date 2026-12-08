# Remove router-added copper only: given vias by position (pass 0) or dangling items from a DRC report.
import sys,re,pcbnew
brd,orig,rpt=sys.argv[1],sys.argv[2],sys.argv[3]
def key(t):
    s,e=t.GetStart(),t.GetEnd()
    return (t.GetClass(),tuple(sorted([(s.x,s.y),(e.x,e.y)])),t.GetLayer(),t.GetNetname())
O={key(t) for t in pcbnew.LoadBoard(orig).GetTracks()}
b=pcbnew.LoadBoard(brd); txt=open(rpt,encoding='utf-8').read().split('\n[')
vias=[];dang=[]
for blk in txt:
    if blk.startswith('clearance') and 'no via inside an SMD pad' in blk:
        for m in re.finditer(r"@\(([-\d.]+) mm, ([-\d.]+) mm\): Via",blk): vias.append((float(m[1]),float(m[2])))
    if blk.startswith('track_dangling') or blk.startswith('via_dangling'):
        m=re.search(r"@\(([-\d.]+) mm, ([-\d.]+) mm\): (Track|Arc|Via) \[([^\]]*)\]",blk)
        if m: dang.append((float(m[1]),float(m[2]),m[4]))
rm=[];kept_orig=0
for t in list(b.GetTracks()):
    hit=False
    if t.GetClass()=='PCB_VIA':
        x,y=pcbnew.ToMM(t.GetPosition().x),pcbnew.ToMM(t.GetPosition().y)
        hit=any(abs(x-a)<0.002 and abs(y-c)<0.002 for a,c in vias) or any(abs(x-a)<0.002 and abs(y-c)<0.002 and n==t.GetNetname() for a,c,n in dang)
    else:
        hit=any(n==t.GetNetname() and t.HitTest(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y)),pcbnew.FromMM(0.01)) for x,y,n in dang)
    if hit:
        if key(t) in O: kept_orig+=1
        else: rm.append(t)
for t in rm: b.Remove(t)
b.Save(brd); print('removed',len(rm),'(vias',sum(t.GetClass()=='PCB_VIA' for t in rm),') original items left alone',kept_orig)

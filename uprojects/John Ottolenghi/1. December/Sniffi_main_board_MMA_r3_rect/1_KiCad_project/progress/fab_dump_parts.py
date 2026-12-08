import pcbnew, sys, json
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
out = []
for f in b.GetFootprints():
    flds = {fl.GetName(): fl.GetText() for fl in f.GetFields()}
    attr = f.GetAttributes()
    typ = "THT" if attr & pcbnew.FP_THROUGH_HOLE else ("SMD" if attr & pcbnew.FP_SMD else "other")
    # pad-based centre (for CPL) = bbox centre of pads
    pads = list(f.Pads())
    if pads:
        xs = [mm(p.GetPosition().x) for p in pads]; ys = [mm(p.GetPosition().y) for p in pads]
        pc = ((min(xs)+max(xs))/2, (min(ys)+max(ys))/2)
    else: pc = None
    out.append(dict(ref=f.GetReference(), value=f.GetValue(), fp=str(f.GetFPID().GetLibItemName()),
        lib=str(f.GetFPID().GetLibNickname()), side="bottom" if f.IsFlipped() else "top",
        x=mm(f.GetPosition().x), y=mm(f.GetPosition().y), rot=f.GetOrientationDegrees(),
        padc=pc, type=typ, dnp=f.IsDNP(), nobom=f.IsExcludedFromBOM(), nopos=f.IsExcludedFromPosFiles(),
        npads=len(pads), **{k: flds.get(k, "") for k in ("Description","Manufacturer","MPN","LCSC","DIGIKEY","Datasheet")}))
json.dump(out, open(sys.argv[2], "w"), indent=1)
print(len(out))

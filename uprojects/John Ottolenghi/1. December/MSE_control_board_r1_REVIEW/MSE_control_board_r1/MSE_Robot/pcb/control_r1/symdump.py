"""print pins of KiCad library symbols:  python symdump.py Lib:Sym [...]"""
import sys, os, pathlib
sys.path.insert(0, os.path.dirname(__file__))
import gen_sch
for a in sys.argv[1:]:
    try: node = gen_sch.flat_symbol(a)
    except KeyError: print(a, "NOT FOUND"); continue
    units = sorted({int(s[1].rsplit("_",2)[1]) for s in gen_sch.children(node,"symbol")})
    pins = gen_sch.sym_pins(node)
    print(a, "units", units, "unit1 pins:", " ".join(f"{n}={nm}({t[:3]})" for n,nm,t,*_ in sorted(pins,key=lambda p:(len(p[0]),p[0]))))

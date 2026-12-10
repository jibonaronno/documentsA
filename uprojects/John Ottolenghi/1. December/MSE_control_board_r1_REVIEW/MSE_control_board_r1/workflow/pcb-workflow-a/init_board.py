"""Start a new board folder from pcb-workflow-a (any Python 3, standard library only).

    python init_board.py DEST --name foo_ctrl --pkg FOO_ctrl_r1 --lib foo [--deliver "FOO PCB r1"]
                         [--example mse_control_r1 | --bare] [--force]

  --name     board file stem         -> DEST/foo_ctrl.kicad_pcb, .kicad_sch, .net, foo_ctrl_passN.ses ...
  --pkg      fab file prefix         -> FOO_ctrl_r1_gerbers.zip, _BOM.csv, _centroid_*.csv ...
  --lib      project library name    -> foo.pretty, foo.kicad_sym, "foo:Part" references
  --deliver  folder under Downloads that make_fab.sh copies the package to (default: --pkg)
  --example  copy that worked example's board files (design.py, placement.py, saved route, patches, docs) as the
             starting point (default mse_control_r1). The pipeline then runs end to end at once; rewrite the files
             for the new board.
  --bare     copy only the generic scripts. You write design.py and placement.py (see reference/).

All scripts come from the MSE4 control board r1. The names mse_control / MSE_control_r1 / "MSE PCB r1" / mse are
replaced with yours in file contents and file names. Board-specific DATA inside some scripts still has to be edited
by hand: see reference/script_reference.md, "Board-specific sections".
"""
import argparse, pathlib, re, shutil, sys

HERE = pathlib.Path(__file__).resolve().parent
TEXT = {".py", ".sh", ".txt", ".md", ".json", ".kicad_mod", ""}      # "" = fp-lib-table / sym-lib-table


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dest")
    ap.add_argument("--name", required=True)
    ap.add_argument("--pkg", required=True)
    ap.add_argument("--lib", required=True)
    ap.add_argument("--deliver")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--example", default="mse_control_r1")
    g.add_argument("--bare", action="store_true")
    ap.add_argument("--force", action="store_true", help="allow a DEST that already has files (they may be overwritten)")
    a = ap.parse_args()
    for v, what in ((a.name, "--name"), (a.lib, "--lib")):
        if not re.fullmatch(r"[A-Za-z0-9_]+", v):
            sys.exit(f"{what} may only use letters, digits and _")

    dest = pathlib.Path(a.dest)
    if dest.exists() and any(dest.iterdir()) and not a.force:
        sys.exit(f"{dest} is not empty (use --force to copy into it anyway)")
    dest.mkdir(parents=True, exist_ok=True)

    copied = []
    for f in sorted((HERE / "scripts").iterdir()):
        shutil.copy2(f, dest / f.name)
        copied.append(dest / f.name)
    if not a.bare:
        ex = HERE / "examples" / a.example
        if not ex.is_dir():
            sys.exit(f"no example {a.example!r} in {HERE / 'examples'}")
        for f in ex.rglob("*"):
            if f.is_file():
                out = dest / f.relative_to(ex)
                out.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, out)
                copied.append(out)

    deliver = a.deliver or a.pkg
    # order matters: longest / most specific first
    subs = [("MSE PCB r1", deliver), ("MSE_control_r1", a.pkg), ("mse_control", a.name),
            ('"mse:', f'"{a.lib}:'), ("'mse:", f"'{a.lib}:"), ("mse.pretty", f"{a.lib}.pretty"),
            ("mse.kicad_sym", f"{a.lib}.kicad_sym"), ('(name "mse")', f'(name "{a.lib}")'),
            ('generator "mse"', f'generator "{a.lib}"')]
    changed = 0
    for p in copied:
        if p.suffix not in TEXT or not p.exists():
            continue
        s = p.read_text(encoding="utf-8")
        t = s
        for x, y in subs:
            t = t.replace(x, y)
        if t != s:
            p.write_text(t, encoding="utf-8", newline="")
            changed += 1
    renamed = []
    for p in sorted(dest.rglob("*"), key=lambda q: -len(q.parts)):
        n = p.name.replace("mse_control", a.name)
        if p.name == "mse.pretty":
            n = f"{a.lib}.pretty"
        if n != p.name:
            p.rename(p.with_name(n))
            renamed.append(n)
    print(f"new board folder: {dest}")
    print(f"  {len(copied)} files copied, {changed} edited, renamed: {', '.join(renamed) or 'none'}")
    print("  next: read SKILL.md, then edit design.py / placement.py and the board-specific sections listed in")
    print("        reference/script_reference.md.  Run:  bash build_all.sh --no-fab")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Bake solved shape parameters back into scripts/lib/params.py.

The solver edits a live copy of P; this writes the result into the single source of
truth so every later phase (materials, vegetation, export) uses the same numbers.
A timestamped backup of params.py is kept next to it.
"""
import os, sys, json, shutil, datetime, pprint
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts/lib"))

SRC = os.path.join(ROOT, "scripts/lib/params.py")
SOL = sys.argv[1] if len(sys.argv) > 1 else "references/analysis/solved_params.json"
sol = json.load(open(os.path.join(ROOT, SOL)))

# --- keep a restorable copy ------------------------------------------------
stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
bak = os.path.join(ROOT, f"scripts/lib/_params_backup_{stamp}.py")
shutil.copy(SRC, bak)

import params as PM
P = dict(PM.P)
newP = sol["params"]

# scalars and sequences the solver is allowed to write back
changed = {}
for k, v in newP.items():
    if k not in P: continue
    old = P[k]
    if isinstance(old, tuple): v = tuple(v)
    if isinstance(old, list) and isinstance(v, list) and old and isinstance(old[0], (list, tuple)):
        v = [tuple(x) for x in v]
    if v != old:
        changed[k] = (old, v)
    P[k] = v

body = ["P = dict("]
pp = pprint.PrettyPrinter(indent=4, width=96, compact=False)
for k, v in P.items():
    body.append(f"    {k} = {pp.pformat(v)},")
body.append(")")
new_block = "\n".join(body)

src = open(SRC).read()
i0 = src.index("P = dict(")
i1 = src.index("\n)\n", i0) + 3
src = src[:i0] + new_block + "\n" + src[i1:]

# also write the solved camera poses
cams = sol.get("cameras", {})
if cams:
    j0 = src.index("CAMERAS = {")
    j1 = src.index("\n}\n", j0) + 3
    old_cams = PM.CAMERAS
    lines = ["CAMERAS = {"]
    for name, spec in old_cams.items():
        s = dict(spec)
        if name in cams:
            s["loc"] = tuple(round(x, 3) for x in cams[name]["loc"])
            s["rot"] = tuple(round(x, 3) for x in cams[name]["rot"])
            s["lens"] = round(cams[name]["lens"], 3)
        lines.append(f'    "{name}": dict(')
        lines.append(f'        loc={tuple(s["loc"])}, rot={tuple(s["rot"])}, lens={s["lens"]},')
        lines.append(f'        res={tuple(s["res"])}, ref="{s["ref"]}"),')
    lines.append("}")
    src = src[:j0] + "\n".join(lines) + "\n" + src[j1:]

open(SRC, "w").write(src)
print(f"backup -> {os.path.relpath(bak, ROOT)}")
print(f"{len(changed)} parameters changed:")
for k, (a, b) in sorted(changed.items()):
    sa, sb = str(a), str(b)
    if len(sa) > 60: sa = sa[:57] + "..."
    if len(sb) > 60: sb = sb[:57] + "..."
    print(f"  {k:24s} {sa}  ->  {sb}")
if cams: print(f"{len(cams)} camera poses written")

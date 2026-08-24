#!/usr/bin/env python3
"""Render REF_03 under several lighting rigs and measure each against the reference.

A shell loop is the wrong tool here: zsh does not word-split unquoted parameter
expansions, so `set -- $cfg` hands the whole string to $1 and every run silently
reuses the previous rig. Drive it from Python where the argument list is a list.
"""
import os, subprocess, sys, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
B = "/Applications/Blender.app/Contents/MacOS/Blender"
M = "blender/Island_Master.blend"

RIGS = [
    # The reference's back wall carries no cast shadow at all - its framing cliffs
    # are dark because they face away, not because something is shadowing them. A
    # 52 degree sun throws the buttresses right across the bowl. Try getting above
    # them. (The baked sun-visibility term is re-baked once a winner is picked.)
    dict(elev=52, azim=-40, sun=11.0, world=1.15, exposure=-0.40),
    dict(elev=62, azim=-40, sun=11.0, world=1.15, exposure=-0.40),
    dict(elev=70, azim=-40, sun=11.0, world=1.15, exposure=-0.40),
    dict(elev=78, azim=-40, sun=11.0, world=1.15, exposure=-0.40),
    dict(elev=70, azim=-15, sun=11.0, world=1.15, exposure=-0.40),
    dict(elev=70, azim=-65, sun=11.0, world=1.15, exposure=-0.40),
]

def run(args):
    return subprocess.run(args, cwd=ROOT, capture_output=True, text=True)

for i, r in enumerate(RIGS):
    tag = f"lsw{i:02d}"
    a = [B, "-b", M, "--python", "scripts/12_lighting.py", "--",
         "--sun", str(r["sun"]), "--world", str(r["world"]),
         "--elev", str(r["elev"]), "--azim", str(r["azim"]),
         "--exposure", str(r["exposure"]), "--view", "Standard",
         "--cloud-cover", "0.40", "--cloud-strength", "1.6", "--save"]
    p = run(a)
    if "LIGHTING_DONE" not in p.stdout:
        print(tag, "LIGHTING FAILED"); print(p.stdout[-800:], p.stderr[-800:]); continue
    p = run([B, "-b", M, "--python", "scripts/21_cliff_iter.py", "--",
             "--out", f"renders/iterations/{tag}", "--samples", "32"])
    if "CLIFF_ITER_DONE" not in p.stdout:
        print(tag, "RENDER FAILED"); print(p.stdout[-500:]); continue
    s = run([sys.executable, "scripts/23_wallstat.py", f"renders/iterations/{tag}.png"])
    line = [l for l in s.stdout.splitlines() if l.startswith("lum") or l.startswith("delta")]
    print(f"{tag} e{r['elev']:>3} a{r['azim']:>4} s{r['sun']:>5} w{r['world']} x{r['exposure']:>6}  "
          + "  ".join(l[14:].strip() for l in line))

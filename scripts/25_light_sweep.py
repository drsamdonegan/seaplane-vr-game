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
    # A high sun pours light onto every horizontal ledge top and starves the
    # vertical faces between them, which is what blew the top decile to 250 while
    # the p75 sat 33 levels under the reference. Lowering it inverts that ratio.
    dict(elev=26, azim=-25, sun=15.0, world=0.42, exposure=-0.16),
    dict(elev=32, azim=-25, sun=15.0, world=0.42, exposure=-0.16),
    dict(elev=38, azim=-25, sun=15.0, world=0.42, exposure=-0.16),
    dict(elev=32, azim=-25, sun=12.0, world=0.55, exposure=-0.10),
    dict(elev=32, azim=-10, sun=15.0, world=0.42, exposure=-0.16),
    dict(elev=26, azim=-25, sun=13.0, world=0.60, exposure=-0.05),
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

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
    # The render's rock is bimodal - fully sunlit surfaces at 240 and ambient-only
    # ones at 140, with a gap between - where the reference has one broad plateau
    # at 180-196. Only the sun-to-ambient ratio closes a gap like that; exposure
    # slides both populations together.
    dict(elev=52, azim=-40, sun=16.0, world=0.75, exposure=0.05),
    dict(elev=52, azim=-40, sun=11.0, world=1.30, exposure=0.02),
    dict(elev=52, azim=-40, sun=8.0,  world=1.75, exposure=-0.02),
    dict(elev=52, azim=-40, sun=5.5,  world=2.20, exposure=-0.08),
    dict(elev=52, azim=-40, sun=8.0,  world=1.75, exposure=-0.25),
    dict(elev=52, azim=-40, sun=5.5,  world=2.20, exposure=-0.30),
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

"""blender -b blender/Island_Master.blend --python scripts/11_silhouette.py -- <outdir>"""
import bpy, os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import silhouette_dump as SD
import solver as S
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
out = os.path.join(SD.ROOT, argv[0] if argv else "renders/diagnostics/silhouette")
# Compare against a waterline-clipped copy: the reference masks stop at the sea,
# so submerged rock and the seabed must not count toward the silhouette.
S.build_fit_geometry(("SM_Island_Macro", "SM_Island_Seabed"))
r = SD.dump(out, isolate=(S.FIT_OBJ,))
with open(os.path.join(out, "iou.json"), "w") as f: json.dump(r, f, indent=2)
print("SIL", json.dumps(r))

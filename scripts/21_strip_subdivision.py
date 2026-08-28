"""Remove redundant terrain subdivision from the currently open blend."""
import bpy

count = 0
for ob in bpy.data.objects:
    if ob.name not in {"SM_Island_Macro", "NOEXPORT_SM_Island_Macro_T3"}:
        continue
    for mod in list(ob.modifiers):
        if mod.type == 'SUBSURF':
            ob.modifiers.remove(mod)
            count += 1
    try:
        ob.cycles.use_adaptive_subdivision = False
    except Exception:
        pass

bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath, compress=True)
print("SUBDIVISION_STRIPPED", count, bpy.data.filepath)

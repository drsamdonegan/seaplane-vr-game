"""Double-precision exact Boolean on the validated outside and repaired volume."""
import importlib.util
from pathlib import Path
import bpy
BASE=Path('C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/rock-patch-v005/solid-repair-author.py')
s=importlib.util.spec_from_file_location('rock_solid_base_v5',BASE)
v5=importlib.util.module_from_spec(s);s.loader.exec_module(v5)
m=v5.m;m.OUT=m.ROOT/'artifacts/islands/island_02/rock-patch-v006'
m.CONFIG=dict(m.CONFIG,revision='rock-patch-v006',union_solver='EXACT')

def boolean(obj,operand,operation):
    m.active(obj);mod=obj.modifiers.new('BoundedRock_'+operation,'BOOLEAN')
    mod.object=operand;mod.operation=operation;mod.solver='EXACT';mod.use_self=False;mod.use_hole_tolerant=True
    bpy.ops.object.modifier_apply(modifier=mod.name)

v5.boolean=boolean
def begin():return v5.begin()
def finish():
    result=v5.finish()
    result['wrapper_author_sha256']=m.sha(Path(__file__))
    return m.write('manifest.json',result)

from pathlib import Path
import bpy,json,hashlib,math,random,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path('C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/ground-dressing-v001')
R=H.parents[3];P=H.with_name('root-contact-v001')/'DriftwoodCove_RootContacts.blend'
GRASS=R/'artifacts/environment/groundcover-v1/ShoreGrass.blend'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def inspect():
 assert sha(P)=='9263c3ec44b0d84fd0141f2d94a9965f4cc3dd9c1b3fb962c53d7bf52b766119'
 bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 terrain=bpy.data.objects['SM_Island02_Continuous69']
 report=dict(pid=os.getpid(),source=str(P),objects=len(bpy.data.objects),terrain=dict(materials=[m.name for m in terrain.data.materials],location=list(terrain.location),scale=list(terrain.scale),bounds=[list(x) for x in terrain.bound_box]),sample_objects=[dict(name=o.name,location=list(o.location),scale=list(o.scale)) for o in list(bpy.data.objects)[:10]])
 with bpy.data.libraries.load(str(GRASS),link=False) as (s,d):d.objects=[n for n in s.objects if n in ['SM_ShoreGrass_'+v for v in 'ABCDE']]
 report['grass']=[dict(name=o.name,bounds=[list(v) for v in o.bound_box],vertices=len(o.data.vertices),materials=[m.name for m in o.data.materials]) for o in d.objects]
 (H/'inspection.json').write_text(json.dumps(report,indent=2));return report

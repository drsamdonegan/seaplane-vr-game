"""Stage coherent recipes without changing the saved game's active selectors."""
from pathlib import Path
import ast,hashlib,json
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');HERE=ROOT/'artifacts/islands/island_02/massing-v032';CONTROL=ROOT/'gates/mcp/aaa04-shore-retention-source-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):assert not p.exists(),p;p.write_text(json.dumps(v,indent=2)+'\n')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
m=read(HERE/'manifest.json');canopy=read(HERE.parent/'canopy-v023/manifest.json')
assert m['source_sha256']=='ed77ddc0fdd87c364fabea01c04d518e6a8592977f077d982e6d1b8833b9c548'
assert canopy['source_sha256']=='7ba68c312512fec20e7f0867e347bfafb59c852e529ba9b63dcf244f309248ed'
assert read(HERE/'bathymetry-equivalence.json')['result']=='QUALIFIED_SHORE_DEPTH_EXACT_ON_V32'
depth=read(HERE.parent/'shore-depth-v001/prepared.json');q=read(HERE.parent/'shore-depth-v001/config.json')
p=read(HERE/'depth-config.json')
p.update(input_parent=q['old_parent'],input_material=q['old_material'],candidate_parent=q['new_parent'],candidate_material=q['new_material'],old_texture=q['old_texture'],texture=q['new_texture'],source_graph_signature=q['old_graph_signature'],graph_signature=depth['graph_signature'],packages=depth['packages'],image_sha256=depth['image_sha256'])
write(HERE/'water-shore-config.json',p)
water=read(ROOT/'scripts/game/new_island_water.json')
water.update(candidate_parent=p['candidate_parent'],candidate_material=p['candidate_material'],local_shore_config='scripts/game/new_island_water_shore.json',stage='SHORE_V32_RETAINED')
water['prepared_packages'].update(depth['packages']);write(HERE/'water-config.json',water)
t=read(HERE.parent/'shore-transition-v001/prepared.json');base='/Game/SeaplaneVR/Islands/Island02/ShoreTransition_V1/'
sources={'Limestone':'/Game/SeaplaneVR/Islands/Island02/Surface_V8/MI_Island02_Limestone.MI_Island02_Limestone','Sediment':'/Game/SeaplaneVR/Islands/Island02/ShoreDetail_V1/MI_ShoreSand.MI_ShoreSand'}
materials={}
for kind,row in t['materials'].items():
    materials[kind]=dict(source=sources[kind],material=base+'MI_'+kind+'.MI_'+kind,parent=base+'M_'+kind+'.M_'+kind,graph=row['graph'])
bindings=[dict(mesh=f'SM_Island02_Sector_{i:02d}',role=role,kind=kind) for i in (3,4) for role,kind in [('rock','Limestone'),('sand','Sediment'),('seabed','Sediment')]]
write(HERE/'shore-transition-config.json',dict(terrain_source_sha256=m['source_sha256'],packages=t['packages'],materials=materials,bindings=bindings,qualification='artifacts/islands/island_02/shore-transition-v001/visual-review.json'))
files=['new_island_art_pipeline.json','new_island_canopy_placement.py','new_island_lagoon.json','new_island_surfaces.json','new_island_water.json']
write(HERE/'selector-baseline.json',{name:sha(ROOT/'scripts/game'/name) for name in files})
for name in files:(HERE/(name+'.before')).write_bytes((ROOT/'scripts/game'/name).read_bytes())
for name in ('new_island_water_shore_native.py','new_island_shore_transition_native.py','new_island_water_native.py','new_island_art_native.py','new_island_lagoon_native.py'):
    ast.parse((ROOT/'scripts/game'/name).read_text())
write(CONTROL/'close-input.json',dict(tool='execute_blender_code',arguments=dict(code="import bpy,os,hashlib; from pathlib import Path; p=Path("+repr(canopy['source'])+"); assert os.getpid()==23240 and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==p.resolve() and hashlib.sha256(p.read_bytes()).hexdigest()=="+repr(canopy['source_sha256'])+"; result=dict(result='CLEAN_QUALIFIED_SOURCE_CLOSE',pid=os.getpid(),source=bpy.data.filepath,dirty=bpy.data.is_dirty,objects=len(bpy.data.objects)); from bl_ext.user_default.mcp import mcp_to_blender_server; mcp_to_blender_server.stop()")))
print(json.dumps(dict(result='RETENTION_RECIPES_STAGED',active_selectors_changed=False,terrain_source_sha256=m['source_sha256'],canopy_source_sha256=canopy['source_sha256'])))

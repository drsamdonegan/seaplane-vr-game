"""Expose existing limestone layers locally beneath the coastal woodland breaks."""
from pathlib import Path
import json
H=Path(__file__).parent
ORIGINAL='/Game/SeaplaneVR/Islands/HomeRefresh_V1/MI_HomeGround01.MI_HomeGround01'
DEST='/Game/SeaplaneVR/Islands/HomeWoodlandComposition_V2'

def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))

def inspect(N,s):
 U=N.U;W=N.module('new_island_water_native');m=U.load_asset(ORIGINAL);parent=m.get_editor_property('parent');signature,graph=W.graph_proof(N,parent)
 rows=[]
 for ap,a in s['before']['actors'].items():
  for cp,c in a['components'].items():
   if ORIGINAL in c.get('materials',[]) and c.get('observable_render_eligible'):
    rows.append(dict(actor=ap,component=cp,label=a['label'],slots=[i for i,x in enumerate(c['materials']) if x==ORIGINAL]))
 record=dict(original=ORIGINAL,parent=parent.get_path_name(),signature=signature,graph=graph,components=rows)
 N.write(H/'ground-inspection.json',record);s['ground_inspection']=record
 return dict(result='EXPOSED_GROUND_MATERIAL_INSPECTED',components=len(rows),parent=record['parent'])

def preview(N,s):
 U=N.U;E=U.MaterialEditingLibrary;proof=s['ground_inspection'];assert not s.get('ground_controls')
 matpath=DEST+'/M_HomeOpenGround02';mipath=DEST+'/MI_HomeOpenGround02';assert not U.EditorAssetLibrary.does_asset_exist(matpath) and not U.EditorAssetLibrary.does_asset_exist(mipath)
 mat=U.EditorAssetLibrary.duplicate_asset(proof['parent'],matpath);mi=U.EditorAssetLibrary.duplicate_asset(ORIGINAL,mipath);assert mat and mi
 node=next(x for x in proof['graph']['nodes'] if x['properties'].get('description')=='Ground coverage, tint and tile breakup')
 target=U.find_object(None,mat.get_path_name()+':'+node['node'].split(':')[-1]);assert target
 original=target.get_editor_property('code');assert original==node['properties']['code']
 code=(H/'ground-mask.hlsl').read_text(encoding='utf-8');target.set_editor_property('code',code)
 errors=list(E.recompile_material(mat));assert not errors,errors;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
 controls={}
 for row in proof['components']:
  c=U.find_object(None,row['component']);c.get_owner().modify();c.modify()
  for i in row['slots']:assert c.get_material(i).get_path_name()==ORIGINAL;c.set_material(i,mi)
  controls[row['component']]=dict(**row,materials=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())],override_materials=[x.get_path_name() if x else None for x in c.get_editor_property('override_materials')])
 s['ground_controls']=controls;s['ground_assets']=[mat.get_path_name(),mi.get_path_name()]
 result=dict(result='UNSAVED_LOCAL_LIMESTONE_GROUND_PREVIEW',assets=s['ground_assets'],components=len(controls),compile_errors=errors,shader_sha256=N.sha(H/'ground-mask.hlsl'))
 N.write(H/'ground-preview.json',result);return result

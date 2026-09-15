import bpy,bmesh,numpy as np,json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path('C:/Users/User/Desktop/seaplane-vr-game');O=Path('D:/SeaplaneVR-Authoring/new-island/aaa03-hero-wall-source-1')
source=R/'artifacts/islands/island_02/hero-wall-v011/DriftwoodCove_HeroWall.blend';parent=R/'artifacts/islands/island_02/canopy-v018/DriftwoodCove_Canopy.blend';target='SM_Island02_Sector_08'
assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve()
def snapshot():
    data={};objects={}
    for o in bpy.data.objects:
        objects[o.name]={'matrix':[list(row) for row in o.matrix_world],'data':o.data.name,'materials':[m.name for m in o.data.materials]}
        if o.data.name in data:continue
        m=o.data;h=hashlib.sha256()
        for attr,prop,count,dtype in [(m.vertices,'co',3,np.float32),(m.loops,'vertex_index',1,np.int32),(m.polygons,'material_index',1,np.int32),(m.polygons,'use_smooth',1,np.bool_)]:
            a=np.empty(len(attr)*count,dtype);attr.foreach_get(prop,a);h.update(a.tobytes())
        for uv in m.uv_layers:
            a=np.empty(len(uv.data)*2,np.float32);uv.data.foreach_get('uv',a);h.update(a.tobytes())
        sharp=m.attributes.get('sharp_edge');sc=0
        if sharp:
            a=np.empty(len(sharp.data),bool);sharp.data.foreach_get('value',a);h.update(a.tobytes());sc=int(a.sum())
        data[m.name]={'sha256':h.hexdigest(),'vertices':len(m.vertices),'faces':len(m.polygons),'sharp_edges':sc,'attributes':[(a.name,a.data_type,a.domain) for a in m.attributes]}
    return {'objects':objects,'data':data}
candidate=snapshot();trees=[]
for o in bpy.data.objects:
    if o.name.startswith('SM_Island02_'):trees.append((o.name,BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())))
assert len(trees)==18
def ground(x,y):
    hits=[]
    for name,tree in trees:
        point,normal,face,d=tree.ray_cast(Vector((x,-y,110)),Vector((0,0,-1)),120)
        if point is not None:hits.append((point.z,normal.z,name))
    return max(hits) if hits else None
p=json.loads((R/'artifacts/islands/island_02/hero-wall-v011/plant-manifest.json').read_text()); moves={r['id']:r for r in p['changes']};q=json.loads((R/'scripts/game/new_island_canopy_v18.json').read_text())['distribution'];roots=[];failed=[]
for row in p['placements']:
    x,y,z=row['location_m'];hit=ground(x,y);feet=[ground(x+a,y+b) for a,b in ((.3,0),(-.3,0),(0,.3),(0,-.3))]
    relief=max(t[0] for t in feet)-min(t[0] for t in feet) if all(feet) else None
    good=bool(hit and all(feet) and hit[0]>=q['minimum_height_m'] and hit[1]>=q['minimum_normal_z'] and abs(hit[0]-row['ground_z_m'])<.0001 and relief<=q['maximum_root_relief_m'])
    record={'id':row['id'],'hit':hit,'height_error_m':hit[0]-row['ground_z_m'] if hit else None,'root_relief_m':relief,'pass':good};roots.append(record)
    if not good:failed.append(record)
bpy.ops.wm.open_mainfile(filepath=str(parent),use_scripts=False,load_ui=False);before=snapshot()
assert sorted(before['objects'])==sorted(candidate['objects']) and len(before['objects'])==840
changed=[]
for name,old in before['objects'].items():
    now=candidate['objects'][name];assert old['materials']==now['materials']
    if name.startswith('Island02_Tree_') and int(name.rsplit('_',1)[1]) in moves:
        move=moves[int(name.rsplit('_',1)[1])];expected=np.array(old['matrix']);expected[:3,3]+=np.array(move['delta_m'])*[1,-1,1];assert np.max(np.abs(expected-np.array(now['matrix'])))<.0001
    else:assert old['matrix']==now['matrix']
    if before['data'][old['data']]!=candidate['data'][now['data']]:changed.append(name)
assert changed==['SM_Island02_Sector_06', 'SM_Island02_Sector_07', 'SM_Island02_Sector_08', 'SM_Island02_Sector_09']
report={'result':'ROCK_PATCH_SOURCE_SCOPE_AND_ROOT_REVIEW','candidate_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'object_count':840,'unchanged_object_geometry_uv_sharp_and_materials':836,'unchanged_object_poses':840-len(moves),'changed_meshes':changed,'root_count':len(roots),'failed_roots':failed,'roots':roots,'old_target':before['data'][before['objects'][target]['data']],'new_target':candidate['data'][candidate['objects'][target]['data']],'declared_plant_translations':list(moves),'scope':'Other836 object geometry/UV/sharp flags/materials exact; Only declared plant translations differ. All822supports independently checked after reopen. Custom corner normals not separately hashed.'}
(R/'artifacts/islands/island_02/hero-wall-v011/source-scope-root-review.json').write_text(json.dumps(report,indent=2)+chr(10))
bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty
result={k:v for k,v in report.items() if k not in ('roots','scope')};result['failed_roots']=failed

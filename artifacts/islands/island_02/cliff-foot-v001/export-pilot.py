"""Blender MCP: export the checked connected wall and short source contact rays."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    source=OUT/'DriftwoodCove_CliffFoot.blend';m=json.loads((OUT/'manifest.json').read_text())
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and sha(source)==m['source_sha256']
    roots=json.loads((OUT/'source-scope-root-review.json').read_text());geo=json.loads((OUT/'geometry-review.json').read_text());joins=json.loads((OUT/'join-inspection.json').read_text())
    assert roots['source_sha256']==geo['source_sha256']==m['source_sha256'] and not roots['failed_roots'] and roots['root_count']==822
    assert all(not r['proper_intersections'] and not r['zero_area_triangles'] for r in geo['records'])
    assert all(r['maximum_gap_m']<.01 for r in joins['candidate'])
    G=runpy.run_path(str(ROOT/'artifacts/islands/island_02/massing-v030/author-qualified-source.py'))
    records=[];expected={};rays=[];names=[f'SM_Island02_Sector_{i:02d}' for i in range(3,13)]
    for name in names:
        o=bpy.data.objects[name];v=np.array([tuple(x.co) for x in o.data.vertices],np.float32);path=OUT/(name+'.fbx');assert not path.exists();signature=G['signature'](o)
        native_name='SM_Island02_CliffFootV1_'+name.rsplit('_',1)[1]
        expected[name]={'vertices_cm':(v*np.array([100,-100,100],np.float32)).tolist()}
        row=dict(name=name,native_name=native_name,vertices=len(v),triangles=len(o.data.polygons),material_slots=[x.name for x in o.data.materials])
        try:
            bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;o.data.name=native_name
            o.data.vertices.foreach_set('co',(v*100).ravel());o.data.update();bpy.context.scene.unit_settings.scale_length=.01
            bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
        assert signature==G['signature'](bpy.data.objects[name]) and sha(source)==m['source_sha256']
        row['fbx_sha256']=sha(path);records.append(row)
    trees=[(o.name,BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())) for o in bpy.data.objects if o.name.startswith('SM_Island02_')]
    for name in names:
        o=bpy.data.objects[name];v=np.array([tuple(x.co) for x in o.data.vertices],np.float32);f=np.array([tuple(x.vertices) for x in o.data.polygons],np.int32)
        centres=v[f].mean(1);normal=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);normal/=np.linalg.norm(normal,axis=1)[:,None]
        radial=centres[:,:2]-[0,-161.16];radial/=np.linalg.norm(radial,axis=1)[:,None]
        eligible=np.flatnonzero((np.sum(normal[:,:2]*radial,axis=1)<-.6)&(centres[:,2]>.4)&(centres[:,2]<9.8))
        eligible=eligible[np.argsort(centres[eligible,2])];assert len(eligible)>100
        accepted=0
        for index in np.linspace(0,len(eligible)-1,90).astype(int):
            face=int(eligible[index]);point=Vector(centres[face]);n=Vector(normal[face]);a=point+n*.8;b=point-n*.8;hits=[]
            for mesh,tree in trees:
                hit,hn,hf,d=tree.ray_cast(a,-n,1.6)
                if hit is not None:hits.append((d,mesh,hit,hf))
            if not hits:continue
            d,mesh,hit,hf=min(hits,key=lambda x:x[0])
            if mesh!=name or (hit-point).length>.002:continue
            rays.append(dict(label=name+'-inner-normal-'+str(accepted),start_m=[a.x,-a.y,a.z],end_m=[b.x,-b.y,b.z],hit_m=[hit.x,-hit.y,hit.z],mesh=mesh,triangle=hf));accepted+=1
            if accepted==16:break
        assert accepted==16,(name,accepted)
    (OUT/'native-expectations.json').write_text(json.dumps(expected,separators=(',',':'))+'\n')
    (OUT/'source-contact-rays.json').write_text(json.dumps(dict(source_sha256=sha(source),rays=rays),indent=2)+'\n')
    plants=json.loads((OUT/'plant-manifest.json').read_text())
    report=dict(result='CLIFF_FOOT_TEN_MESHES_EXPORTED',source_sha256=sha(source),meshes=records,expectations_sha256=sha(OUT/'native-expectations.json'),contacts_sha256=sha(OUT/'source-contact-rays.json'),plants_sha256=sha(OUT/'plant-manifest.json'),plant_ids=[r['id'] for r in plants['changes']],author_sha256=sha(Path(__file__)),source_reopened_exact=True)
    (OUT/'export-manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    return dict(result=report['result'],meshes=len(records),contacts=len(rays),plant_moves=len(report['plant_ids']),source_sha256=report['source_sha256'])

"""Blender MCP: retain the reviewed bough pilot in the complete canopy source."""
from pathlib import Path
import copy,hashlib,itertools,json
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
CONFIG=ROOT/'scripts/game/new_island_bough_retention_v1.json'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):Path(p).write_text(json.dumps(v,indent=2)+'\n')

def main():
    cfg=read(CONFIG);p=read(ROOT/cfg['previous_config']);previous=ROOT/p['source_directory']
    old=read(previous/'manifest.json');original=Path(old['source'])
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==original.resolve()
    assert sha(original)==old['source_sha256']==cfg['previous_source_sha256']
    assert len(bpy.data.objects)==840 and old['count']==822
    qualification=read(cfg['qualification'])
    assert qualification['result']=='BOUGH_PILOT_QUALIFIED' and qualification['changed_instances']==cfg['instances']
    for path,digest in qualification['evidence'].items():assert sha(path)==digest,path
    native=read(ROOT/cfg['native_config']);runtime=read(ROOT/native['runtime_review_config'])
    for filename,digest in runtime['prototype_packages'].items():
        path=ROOT/'unreal/SeaplaneVR/Content'/(native['native_directory'][6:]+'/'+filename)
        assert sha(path)==digest,path
    sr=read(ROOT/cfg['source_recipe']);folder=ROOT/sr['source_directory'];crown=read(folder/'manifest.json')
    donor_path=ROOT/cfg['donor_blend'];assert sha(donor_path)==cfg['donor_sha256']
    out=ROOT/cfg['source_directory']
    assert out.is_dir() and out.resolve()==Path(cfg['source_storage_directory']).resolve() and not any(out.iterdir())
    prototype=cfg['prototype'];placements=[r for r in old['placements'] if r['prototype']==prototype]
    assert len(placements)==cfg['instances'];targets={'Island02_Tree_%04d'%r['id'] for r in placements}
    before={o.name:dict(matrix=[list(v) for v in o.matrix_world],data=o.data.name,
        hidden=o.hide_render,viewport=o.hide_viewport,props=dict(o.items())) for o in bpy.data.objects}
    name=next(v['name'] for v in sr['variants'] if v['replaces']==prototype)
    with bpy.data.libraries.load(str(donor_path),link=False) as (available,loaded):
        assert name in available.objects;loaded.objects=[name]
    donor=loaded.objects[0];donor.data=donor.data.copy();donor.data.calc_loop_triangles()
    assert len(donor.data.loop_triangles)==crown['lods'][0]['triangles']
    assert list(donor.location)==[0,0,0] and list(donor.scale)==[1,1,1]
    # Copy the two leaf materials so the previous natural crowns retain their palette.
    tint=native['leaf_cluster_materials']['leaf_tint']
    for index in (1,3):
        material=donor.data.materials[index].copy();donor.data.materials[index]=material
        material.name='Island02_BoughV6_'+sr['export_material_roles'][index]
        gains=[n for n in material.node_tree.nodes if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY']
        assert len(gains)==1 and not gains[0].inputs[2].is_linked
        assert max(abs(a-b) for a,b in zip(gains[0].inputs[2].default_value,sr['leaf_tint']))<1e-6
        gains[0].inputs[2].default_value=(native['leaf_cluster_materials'].get('cluster_tint',tint) if index==3 else tint)
    proto=next(r for r in p['prototypes'] if r['name']==prototype)
    lo=[min(r['bounds_unreal_cm'][0][i] for r in crown['lods']) for i in range(3)]
    hi=[max(r['bounds_unreal_cm'][1][i] for r in crown['lods']) for i in range(3)]
    assert all(proto['bounds_cm'][0][i]-.001<=lo[i]<=hi[i]<=proto['bounds_cm'][1][i]+.001 for i in range(3))
    mesh_path=native['native_directory']+'/'+name+'.'+name
    materials=[native['native_directory']+'/M_Island02_'+role for role in sr['export_material_roles']]
    p.setdefault('direct_materials',{}).update({path:runtime['prototype_packages'][path.rsplit('/',1)[1]+'.uasset'] for path in materials})
    p.setdefault('additional_tree_sources',{})[donor_path.relative_to(ROOT).as_posix()]=cfg['donor_sha256']
    proto.update(mesh=mesh_path,mesh_sha256=runtime['prototype_packages'][name+'.uasset'],bounds_cm=[lo,hi],
        triangles=[r['triangles'] for r in crown['lods']],screen_sizes=native['lod_screen_sizes'],materials=materials,override_material_count=4)
    p.update(revision=14,source_directory=cfg['source_directory'],intent='Retain seventeen reviewed darker bough crowns; all822 poses, other805 plants and V25 terrain preserved.')
    p['bough_pilot']=dict(prototype=prototype,instances=cfg['instances'],previous_source_sha256=old['source_sha256'],
        source_sha256=cfg['donor_sha256'],qualification_sha256=sha(cfg['qualification']),leaf_tint=tint,
        cluster_tint=native['leaf_cluster_materials'].get('cluster_tint',tint),
        expected_map_sha256=cfg['expected_map_sha256'],native_config=cfg['native_config'])
    report=copy.deepcopy(old)
    for row in report['placements']:
        key='Island02_Tree_%04d'%row['id']
        if key not in targets:continue
        obj=bpy.data.objects[key];obj.data=donor.data;obj['native_prototype']=mesh_path
        points=[obj.matrix_world@Vector((x/100,-y/100,z/100)) for x,y,z in itertools.product(*zip(lo,hi))]
        points=[[v.x,-v.y,v.z] for v in points]
        row['bounds_m']=[[min(v[i] for v in points) for i in range(3)],[max(v[i] for v in points) for i in range(3)]]
        row['radius_m']=max((hi[i]-lo[i])/200*row['scale'][i] for i in (0,1))
        assert not any(all(row['bounds_m'][0][i]<=q['high'][i] and row['bounds_m'][1][i]>=q['low'][i] for i in range(3)) for q in p['protected_prisms_m'])
    bpy.data.objects.remove(donor,do_unlink=True)
    for image in bpy.data.images:
        if image.source=='FILE' and image.filepath:
            image.filepath=str(Path(bpy.path.abspath(image.filepath)).resolve());assert Path(image.filepath).is_file()
    write(out/'authoring-config.json',p);write(ROOT/cfg['new_config'],p)
    (out/'authoring-script.py').write_bytes(Path(__file__).read_bytes())
    report.update(source=str(out/p['blend_name']),config_sha256=sha(out/'authoring-config.json'),
        author_sha256=sha(__file__),previous_source_sha256=old['source_sha256'],scope=p['intent'],bough_pilot=p['bough_pilot'])
    bpy.ops.wm.save_as_mainfile(filepath=report['source'],compress=True)
    bpy.ops.wm.open_mainfile(filepath=report['source'],use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and set(before)==set(bpy.data.objects.keys())
    for key,prior in before.items():
        obj=bpy.data.objects[key]
        assert [list(v) for v in obj.matrix_world]==prior['matrix'] and obj.hide_render==prior['hidden'] and obj.hide_viewport==prior['viewport']
        if key not in targets:assert obj.data.name==prior['data'] and dict(obj.items())==prior['props']
        else:assert obj['native_prototype']==mesh_path
    for oldrow,row in zip(old['placements'],report['placements']):
        for key in oldrow:
            if key not in ('bounds_m','radius_m'):assert oldrow[key]==row[key],(row['id'],key)
    report['source_sha256']=sha(Path(report['source']));write(out/'manifest.json',report)
    result=dict(result='BOUGH_CANOPY_SOURCE_PASS',source_sha256=report['source_sha256'],changed_mesh_instances=cfg['instances'],
        unchanged_poses=822,unchanged_other_plants=822-cfg['instances'],unchanged_terrain_objects=18,leaf_tint=tint)
    write(out/'bough-verification.json',result);return result

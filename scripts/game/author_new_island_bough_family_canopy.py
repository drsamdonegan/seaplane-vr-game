"""Retain the reviewed four-variant bough family in the complete Blender world source."""
from pathlib import Path
import copy,hashlib,itertools,json
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
CONFIG=ROOT/'scripts/game/new_island_bough_family_retention_v1.json'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):Path(p).write_text(json.dumps(v,indent=2)+'\n')

def main(config_path=None):
    cfg=read(config_path or CONFIG);p=read(ROOT/cfg['previous_config']);old=read(ROOT/p['source_directory']/'manifest.json')
    original=Path(old['source'])
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==original.resolve()
    assert sha(original)==old['source_sha256']==cfg['previous_source_sha256']
    assert len(bpy.data.objects)==840 and old['count']==822
    q=read(cfg['qualification']);assert q['result']=='BOUGH_PILOT_QUALIFIED' and q['changed_instances']==cfg['instances']
    for path,digest in q['evidence'].items():assert sha(path)==digest,path
    native=read(ROOT/cfg['native_config']);runtime=read(ROOT/native['runtime_review_config'])
    for filename,digest in runtime['prototype_packages'].items():
        assert sha(ROOT/'unreal/SeaplaneVR/Content'/(native['native_directory'][6:]+'/'+filename))==digest
    sr=read(ROOT/cfg['source_recipe']);folder=ROOT/sr['source_directory'];crown=read(folder/'manifest.json')
    donor_path=folder/sr['blend_name'];assert sha(donor_path)==crown['blend_sha256']
    out=ROOT/cfg['source_directory'];assert out.is_dir() and out.resolve()==Path(cfg['source_storage_directory']).resolve() and not any(out.iterdir())
    prototypes={v['replaces']:v['name'] for v in sr['variants']};assert set(prototypes)==set(cfg['prototypes'])
    targets={'Island02_Tree_%04d'%row['id']:row for row in old['placements'] if row['prototype'] in prototypes}
    assert len(targets)==cfg['instances']
    before={o.name:dict(matrix=[list(v) for v in o.matrix_world],data=o.data.name,hidden=o.hide_render,viewport=o.hide_viewport,props=dict(o.items())) for o in bpy.data.objects}
    with bpy.data.libraries.load(str(donor_path),link=False) as (available,loaded):
        assert set(prototypes.values())<=set(available.objects);loaded.objects=list(prototypes.values())
    donors=dict(zip(prototypes.values(),loaded.objects));bindings={};bounds={}
    materials=[native['native_directory']+'/M_Island02_'+role for role in sr['export_material_roles']]
    p.setdefault('direct_materials',{}).update({path:runtime['prototype_packages'][path.rsplit('/',1)[1]+'.uasset'] for path in materials})
    p.setdefault('additional_tree_sources',{})[donor_path.relative_to(ROOT).as_posix()]=crown['blend_sha256']
    for prototype,name in prototypes.items():
        donor=donors[name];donor.data.calc_loop_triangles();rows=[r for r in crown['lods'] if r['replaces']==prototype]
        assert len(rows)==4 and len(donor.data.loop_triangles)==rows[0]['triangles']
        assert list(donor.location)==[0,0,0] and list(donor.scale)==[1,1,1]
        for index,key in cfg.get('source_tint_checks', ((1,'leaf_tint'),(3,'cluster_tint'))):
            gains=[n for n in donor.data.materials[index].node_tree.nodes if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY']
            assert len(gains)==1 and max(abs(a-b) for a,b in zip(gains[0].inputs[2].default_value,sr[key]))<1e-6
        proto=next(v for v in p['prototypes'] if v['name']==prototype)
        lo=[min(r['bounds_unreal_cm'][0][i] for r in rows) for i in range(3)];hi=[max(r['bounds_unreal_cm'][1][i] for r in rows) for i in range(3)]
        assert all(proto['bounds_cm'][0][i]-.001<=lo[i]<=hi[i]<=proto['bounds_cm'][1][i]+.001 for i in range(3))
        path=native['native_directory']+'/'+name+'.'+name;bindings[prototype]=path;bounds[prototype]=(lo,hi)
        proto.update(mesh=path,mesh_sha256=runtime['prototype_packages'][name+'.uasset'],bounds_cm=[lo,hi],triangles=[r['triangles'] for r in rows],screen_sizes=native['lod_screen_sizes'],materials=materials,override_material_count=cfg.get('override_material_count',4))
    report=copy.deepcopy(old)
    for row in report['placements']:
        key='Island02_Tree_%04d'%row['id']
        if key not in targets:continue
        prototype=row['prototype'];obj=bpy.data.objects[key];obj.data=donors[prototypes[prototype]].data;obj['native_prototype']=bindings[prototype]
        lo,hi=bounds[prototype]
        points=[obj.matrix_world@Vector((x/100,-y/100,z/100)) for x,y,z in itertools.product(*zip(lo,hi))]
        points=[[v.x,-v.y,v.z] for v in points]
        row['bounds_m']=[[min(v[i] for v in points) for i in range(3)],[max(v[i] for v in points) for i in range(3)]]
        row['radius_m']=max((hi[i]-lo[i])/200*row['scale'][i] for i in (0,1))
        assert not any(all(row['bounds_m'][0][i]<=s['high'][i] and row['bounds_m'][1][i]>=s['low'][i] for i in range(3)) for s in p['protected_prisms_m'])
    for donor in donors.values():bpy.data.objects.remove(donor,do_unlink=True)
    for image in bpy.data.images:
        if image.source=='FILE' and image.filepath:
            image.filepath=str(Path(bpy.path.abspath(image.filepath)).resolve());assert Path(image.filepath).is_file()
    p.update(revision=cfg.get('revision',15),source_directory=cfg['source_directory'],intent=cfg.get('intent','Retain fifty reviewed A02..A05 bough crowns; all822 poses, other772 plants including29 natural crowns, and V25 terrain preserved.'))
    metadata_key=cfg.get('metadata_key','bough_family')
    p[metadata_key]=dict(prototypes=cfg['prototypes'],instances=cfg['instances'],source_sha256=crown['blend_sha256'],qualification_sha256=sha(cfg['qualification']),native_config=cfg['native_config'])
    write(out/'authoring-config.json',p);write(ROOT/cfg['new_config'],p);(out/'authoring-script.py').write_bytes(Path(__file__).read_bytes())
    report.update(source=str(out/p['blend_name']),config_sha256=sha(out/'authoring-config.json'),author_sha256=sha(__file__),previous_source_sha256=old['source_sha256'],scope=p['intent'])
    report[metadata_key]=p[metadata_key]
    bpy.ops.wm.save_as_mainfile(filepath=report['source'],compress=True);bpy.ops.wm.open_mainfile(filepath=report['source'],use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and set(before)==set(bpy.data.objects.keys())
    for key,prior in before.items():
        obj=bpy.data.objects[key];assert [list(v) for v in obj.matrix_world]==prior['matrix'] and obj.hide_render==prior['hidden'] and obj.hide_viewport==prior['viewport']
        if key not in targets:assert obj.data.name==prior['data'] and dict(obj.items())==prior['props']
        else:assert obj['native_prototype']==bindings[targets[key]['prototype']]
    for a,b in zip(old['placements'],report['placements']):
        for key in a:
            if key not in ('bounds_m','radius_m'):assert a[key]==b[key]
    report['source_sha256']=sha(Path(report['source']));write(out/'manifest.json',report)
    result=dict(result='BOUGH_FAMILY_CANOPY_SOURCE_PASS',source_sha256=report['source_sha256'],changed_mesh_instances=cfg['instances'],unchanged_poses=822,unchanged_other_plants=822-cfg['instances'],unchanged_terrain_objects=18)
    write(out/'bough-family-verification.json',result);return result

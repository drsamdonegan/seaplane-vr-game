"""Reproject the accepted plant layout onto V15 and save a complete updated Blender source."""
from pathlib import Path
import copy
import hashlib
import json
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[2]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')

def main():
    old_dir=ROOT/'artifacts/islands/island_02/canopy-v008';old=read(old_dir/'manifest.json')
    terrain=read(ROOT/'scripts/game/new_island_massing_v15.json');source=ROOT/terrain['source_directory']
    ground=read(source/'manifest.json');audit=read(source/'compact-audit.json')
    assert audit['result']=='HERO_GEOLOGY_SOURCE_AUDIT_PASS' and audit['source_sha256']==ground['source_sha256']
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==Path(ground['source']).resolve()
    assert sha(Path(ground['source']))==ground['source_sha256'] and sha(Path(old['source']))==old['source_sha256']
    out=ROOT/'artifacts/islands/island_02/canopy-v009';assert not out.exists()
    p=copy.deepcopy(read(ROOT/'scripts/game/new_island_canopy_v8.json'))
    p.update(source_directory=out.relative_to(ROOT).as_posix(),terrain_config='new_island_massing_v15.json',terrain_sha256=ground['source_sha256'])
    p['reprojection']=dict(previous_source=old['source'],previous_source_sha256=old['source_sha256'],intent='Retain all accepted plant poses after measuring their unchanged dry-cliff support on V15.')
    surfaces=[]
    for o in bpy.data.objects:
        assert o.type=='MESH' and o.name.startswith('SM_Island02_')
        surfaces.append((o.name,BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())))
    assert len(surfaces)==18
    controls=[]
    for row in old['placements']:
        x,y,_=row['location_m'];g=row['ground_z_m'];hits=[]
        for name,tree in surfaces:
            q,n,i,t=tree.ray_cast(Vector((x,-y,g+1)),Vector((0,0,-1)),2)
            if q is not None:hits.append((q.z,name))
        assert hits
        z,name=max(hits);error=abs(z-g)
        assert name==row['ground_mesh'] and error<.0001,'A plant needs an actual moved pose; do not silently accept changed support'
        controls.append(dict(id=row['id'],mesh=name,old_z_m=g,new_z_m=z,error_m=error))
    with bpy.data.libraries.load(old['source'],link=False) as (available,loaded):
        loaded.objects=[n for n in available.objects if n.startswith('Island02_Tree_')]
    assert len(loaded.objects)==old['count']
    plants=bpy.data.collections.new('Island02_WoodedRim');bpy.context.scene.collection.children.link(plants)
    for o in loaded.objects:plants.objects.link(o)
    out.mkdir(parents=True);write(out/'authoring-config.json',p)
    write(ROOT/'scripts/game/new_island_canopy_v9.json',p)
    report=copy.deepcopy(old)
    report.update(source=str(out/p['blend_name']),config_sha256=sha(out/'authoring-config.json'),terrain_sha256=p['terrain_sha256'],
                  author_sha256=sha(Path(__file__)),reprojection_source_sha256=old['source_sha256'],
                  scope='Every accepted root reprojected against V15; all poses retained within 0.1 mm. Native checks remain required.')
    bpy.ops.wm.save_as_mainfile(filepath=report['source'],compress=True)
    bpy.ops.wm.open_mainfile(filepath=report['source'],use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty
    for row in report['placements']:
        o=bpy.data.objects['Island02_Tree_%04d'%row['id']]
        expected=[row['location_m'][0],-row['location_m'][1],row['location_m'][2]]
        assert max(abs(o.location[a]-expected[a]) for a in range(3))<.0001
    report['source_sha256']=sha(Path(report['source']));write(out/'manifest.json',report)
    write(out/'reprojection.json',dict(result='CANOPY_REPROJECTION_PASS',terrain_sha256=p['terrain_sha256'],controls=controls,
                                      unchanged_poses=report['count'],maximum_error_m=max(r['error_m'] for r in controls)))
    return dict(result='CANOPY_REPROJECTION_PASS',source_sha256=report['source_sha256'],plants=report['count'],
                maximum_error_m=max(r['error_m'] for r in controls),native_configuration='new_island_canopy_v9.json')

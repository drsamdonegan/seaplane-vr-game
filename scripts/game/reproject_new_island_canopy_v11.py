"""Reproject retained trees onto V21, retaining the existing root and spacing criteria."""
from pathlib import Path
import copy,hashlib,json,math
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[2]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')

def main():
    old=read(ROOT/'artifacts/islands/island_02/canopy-v009/manifest.json')
    terrain=read(ROOT/'scripts/game/new_island_massing_v21.json');source=ROOT/terrain['source_directory']
    manifest=read(source/'manifest.json');audit=read(source/'compact-audit.json')
    assert audit['result']=='CLIFF_SOURCE_AUDIT_PASS' and audit['source_sha256']==manifest['source_sha256']
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==Path(manifest['source']).resolve()
    assert sha(Path(manifest['source']))==manifest['source_sha256'] and sha(Path(old['source']))==old['source_sha256']
    out=ROOT/'artifacts/islands/island_02/canopy-v011';assert not out.exists()
    p=copy.deepcopy(read(ROOT/'scripts/game/new_island_canopy_v9.json'))
    p.update(source_directory=out.relative_to(ROOT).as_posix(),terrain_config='new_island_massing_v21.json',terrain_sha256=manifest['source_sha256'])
    p['reprojection']=dict(previous_source=old['source'],previous_source_sha256=old['source_sha256'],
        intent='Retain plant identity, prototype, yaw and scale. Reproject vertical support; move an unsupported root locally only under unchanged slope, relief, spacing and gameplay constraints.',
        local_search_radii_m=[.3,.6,.9,1.2,1.8,2.4,3.0,3.6],local_search_directions=24,maximum_vertical_change_m=12,
        reviewed_local_offsets_m={'438':[6.0,2.7]},relocation_evidence='D:/SeaplaneVR-Authoring/new-island/aaa03-arch-v21/root438-diagnostic.json')
    trees=[(o.name,BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())) for o in bpy.data.objects]
    assert len(trees)==18 and all(name.startswith('SM_Island02_') for name,_ in trees)
    def ground(x,y):
        hits=[]
        for name,tree in trees:
            point,normal,face,distance=tree.ray_cast(Vector((x,-y,110)),Vector((0,0,-1)),120)
            if point is not None:hits.append((point.z,normal.z,name))
        return max(hits) if hits else None
    d=p['distribution'];placements=copy.deepcopy(old['placements']);controls=[]
    for previous,row in zip(old['placements'],placements):
        x0,y0,z0=previous['location_m'];choices=[(0,0)]
        if str(row['id']) in p['reprojection']['reviewed_local_offsets_m']:
            choices.append(tuple(p['reprojection']['reviewed_local_offsets_m'][str(row['id'])]))
        for radius in p['reprojection']['local_search_radii_m']:
            for k in range(p['reprojection']['local_search_directions']):
                angle=2*math.pi*k/p['reprojection']['local_search_directions'];choices.append((radius*math.cos(angle),radius*math.sin(angle)))
        accepted=None
        for dx,dy in choices:
            x=x0+dx;y=y0+dy;g=ground(x,y)
            if not g or g[0]<d['minimum_height_m'] or g[1]<d['minimum_normal_z']:continue
            feet=[ground(x+a,y+b) for a,b in ((.3,0),(-.3,0),(0,.3),(0,-.3))]
            if not all(feet):continue
            relief=max(q[0] for q in feet)-min(q[0] for q in feet)
            if relief>d['maximum_root_relief_m']:continue
            if dx or dy:
                if any(other['id']!=row['id'] and math.hypot(x-other['location_m'][0],y-other['location_m'][1])<d['spacing_factor']*(row['radius_m']+other['radius_m']) for other in placements):continue
            dz=g[0]-previous['ground_z_m']
            if abs(dz)<.0001:dz=0
            assert abs(dz)<=p['reprojection']['maximum_vertical_change_m']
            bounds=[[previous['bounds_m'][side][axis]+[dx,dy,dz][axis] for axis in range(3)] for side in range(2)]
            if any(all(bounds[0][a]<=pr['high'][a] and bounds[1][a]>=pr['low'][a] for a in range(3)) for pr in p['protected_prisms_m']):continue
            accepted=(dx,dy,dz,g,relief,bounds);break
        assert accepted is not None,('Retained plant needs a separately reviewed relocation',row['id'])
        dx,dy,dz,g,relief,bounds=accepted
        row.update(location_m=[x0+dx,y0+dy,z0+dz],ground_z_m=previous['ground_z_m']+dz,ground_mesh=g[2],root_relief_m=relief,bounds_m=bounds)
        controls.append(dict(id=row['id'],delta_m=[dx,dy,dz],measured_ground_z_m=g[0],ground_normal_z=g[1],root_relief_m=relief,ground_mesh=g[2]))
    with bpy.data.libraries.load(old['source'],link=False) as (available,loaded):
        loaded.objects=[n for n in available.objects if n.startswith('Island02_Tree_')]
    assert len(loaded.objects)==old['count'];byname={o.name:o for o in loaded.objects}
    collection=bpy.data.collections.new('Island02_WoodedRim');bpy.context.scene.collection.children.link(collection)
    for row in placements:
        o=byname['Island02_Tree_%04d'%row['id']];collection.objects.link(o)
        o.location=(row['location_m'][0],-row['location_m'][1],row['location_m'][2])
    out.mkdir(parents=True);write(out/'authoring-config.json',p);write(ROOT/'scripts/game/new_island_canopy_v11.json',p)
    report=copy.deepcopy(old);report.update(source=str(out/p['blend_name']),config_sha256=sha(out/'authoring-config.json'),
        terrain_sha256=p['terrain_sha256'],author_sha256=sha(Path(__file__)),reprojection_source_sha256=old['source_sha256'],placements=placements,
        scope='V21 support and root footprint verified for every retained plant; rigid translations only. Native transforms, bounds and appearance remain to verify.')
    bpy.ops.wm.save_as_mainfile(filepath=report['source'],compress=True)
    bpy.ops.wm.open_mainfile(filepath=report['source'],use_scripts=False,load_ui=False);assert not bpy.data.is_dirty
    for row in placements:
        o=bpy.data.objects['Island02_Tree_%04d'%row['id']];expected=[row['location_m'][0],-row['location_m'][1],row['location_m'][2]]
        assert max(abs(o.location[a]-expected[a]) for a in range(3))<.0001
        assert abs(o.rotation_euler[2]+math.radians(row['yaw_deg']))<1e-6 and max(abs(o.scale[a]-row['scale'][a]) for a in range(3))<1e-6
    report['source_sha256']=sha(Path(report['source']));write(out/'manifest.json',report)
    result=dict(result='CANOPY_REPROJECTION_PASS',source_sha256=report['source_sha256'],terrain_sha256=p['terrain_sha256'],plants=report['count'],
        translated_plants=sum(any(abs(v)>.0001 for v in row['delta_m']) for row in controls),
        locally_relocated=[row for row in controls if math.hypot(*row['delta_m'][:2])>.0001],
        maximum_root_relief_m=max(row['root_relief_m'] for row in controls),controls=controls)
    write(out/'reprojection.json',result)
    return {k:v for k,v in result.items() if k!='controls'}

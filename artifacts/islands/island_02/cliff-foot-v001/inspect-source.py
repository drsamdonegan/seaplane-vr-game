from pathlib import Path
import bpy,numpy as np,json,hashlib,os
OUT=Path(__file__).parent;ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
def run():
    q=json.loads((OUT/'config.json').read_text());source=ROOT/q['parent']
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and hashlib.sha256(source.read_bytes()).hexdigest()==q['parent_sha256']
    rows=[]
    for i in q['sectors']:
        o=bpy.data.objects[f'SM_Island02_Sector_{i:02d}'];v=np.array([tuple(x.co) for x in o.data.vertices],np.float32)
        base=np.load(ROOT/'artifacts/islands/island_02/massing-v030'/(o.name+'.npz'))['blender_vertices_m'];assert np.array_equal(v,base)
        grid=v[:33640].reshape(145,232,3);xy=grid[:,:,:2]*[1,-1]-q['centre_xy_m'];radius=np.linalg.norm(xy,axis=2)
        rows.append(dict(name=o.name,vertices=len(v),triangles=len(o.data.polygons),foot_height_range_m=[float(grid[:,3,2].min()),float(grid[:,3,2].max())],beach_width_range_m=[float((radius[:,3]-radius[:,2]).min()),float((radius[:,3]-radius[:,2]).max())],shore_height_range_m=[float(grid[:,2,2].min()),float(grid[:,2,2].max())],monotone_inner_profiles=bool(np.all(np.diff(grid[:,3:133,2],axis=1)>0))))
    plants=[o for o in bpy.data.objects if o.name.startswith('Island02_Tree_')];assert len(plants)==822 and len(bpy.data.objects)==840
    result=dict(pid=os.getpid(),source_sha256=q['parent_sha256'],objects=840,plants=822,minimum_plant_root_z_m=min(o.location.z for o in plants),records=rows,retained_terrain_coordinates_exact=True)
    (OUT/'inspection.json').write_text(json.dumps(result,indent=2)+'\n');return result

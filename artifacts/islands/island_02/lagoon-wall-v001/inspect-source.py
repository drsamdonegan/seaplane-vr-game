"""Read the actual retained inner-wall chart and plant support locations before sculpting."""
from pathlib import Path
import bpy,numpy as np,hashlib,json,os
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent
def run():
    source=ROOT/'artifacts/islands/island_02/canopy-v021/DriftwoodCove_Canopy.blend'
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and len(bpy.data.objects)==840
    assert hashlib.sha256(source.read_bytes()).hexdigest()=='b2d43575d3e058c6a36f4003a7db7dcce4ce3b780ddd43e1842a4cfd8d2f7b37'
    rows=[];arrays={}
    for i in range(16):
        o=bpy.data.objects[f'SM_Island02_Sector_{i:02d}'];v=np.array([tuple(x.co) for x in o.data.vertices],np.float32);grid=v[:33640].reshape(145,232,3)
        xy=grid[:,:,:2]*[1,-1]-[0,161.16];r=np.linalg.norm(xy,axis=2);a=np.rad2deg(np.arctan2(xy[:,:,1],xy[:,:,0]))
        rows.append(dict(name=o.name,vertices=len(v),faces=len(o.data.polygons),chart_angles_deg=[float(a[:,5].min()),float(a[:,5].max())],lower_z_m=[float(grid[:,5,2].min()),float(grid[:,5,2].max())],upper_z_m=[float(grid[:,132,2].min()),float(grid[:,132,2].max())],inner_radius_range_m=[float(r[:,5:133].min()),float(r[:,5:133].max())],materials=[m.name for m in o.data.materials]))
        arrays[o.name+'_vertices']=v;arrays[o.name+'_faces']=np.array([tuple(f.vertices) for f in o.data.polygons],np.int32)
    p=json.loads((ROOT/'artifacts/islands/island_02/canopy-v021/manifest.json').read_text());near=[]
    for row in p['placements']:
        x,y,z=row['location_m'];radius=float(np.hypot(x,y-161.16))
        if radius<100:near.append(dict(id=row['id'],radius_m=radius,z_m=z,location_m=row['location_m'],ground_mesh=row['ground_mesh'],prototype=row['prototype']))
    np.savez_compressed(OUT/'retained-arrays.npz',**arrays)
    result=dict(result='RETAINED_INNER_CHART_INSPECTED',pid=os.getpid(),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),terrain=rows,plants_within100m=near,dirty=False)
    (OUT/'inspection.json').write_text(json.dumps(result,indent=2)+'\n')
    return dict(result=result['result'],pid=result['pid'],terrain=rows,plants_within100m=len(near),near_plant_z_min=min(r['z_m'] for r in near))

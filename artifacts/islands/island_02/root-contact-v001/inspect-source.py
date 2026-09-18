"""Read the current source and inspect actual plant bases against local terrain."""
from pathlib import Path
import bpy,numpy as np,json,runpy,os,hashlib,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('cliff-topology-v011');S=P/'DriftwoodCove_CliffTopology.blend'

def run():
    assert not bpy.data.is_dirty
    started=time.monotonic()
    with S.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==json.loads((P/'source-manifest.json').read_text())['source_sha256']
    bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False)
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];sig=G['signature']
    readback=json.loads((P/'source-readback.json').read_text());terrain=bpy.data.objects['SM_Island02_Continuous69']
    snap=runpy.run_path(str(H.with_name('cliff-cage-v067')/'save-study.py'))['plant_snapshot'](sig)
    assert json.loads(json.dumps(sig(terrain)))==readback['terrain_signature'] and snap==readback['plant_signatures']
    tree=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());types={};records=[]
    ids=[0,1,30,39,131,194,329,565,638]
    for i in ids:
        o=bpy.data.objects[f'Island02_Tree_{i:04}'];m=o.data;v=arr(m.vertices,'co',3,np.float32);m.calc_loop_triangles();f=arr(m.loop_triangles,'vertices',3,np.int32)
        if m.name not in types:
            levels=[]
            for z in [.03,.1,.2,.3,.5,.75,1]:
                band=v[(v[:,2]>=z-.015)&(v[:,2]<=z+.015)]
                levels.append(dict(z=z,vertices=int((v[:,2]<=z).sum()),band_vertices=len(band),radius_quantiles=np.quantile(np.linalg.norm(band[:,:2],axis=1),[0,.5,.9,1]).tolist() if len(band) else []))
            roles=arr(m.polygons,'material_index',1,np.int32);tri_roles=roles[arr(m.loop_triangles,'polygon_index',1,np.int32)]
            types[m.name]=dict(vertices=len(v),triangles=len(f),materials=[x.name for x in m.materials],levels=levels,low_triangle_materials={m.materials[int(k)].name:int(((tri_roles==k)&(v[f,2].min(1)<.5)).sum()) for k in np.unique(tri_roles)})
        M=np.asarray(o.matrix_world);world=v@M[:3,:3].T+M[:3,3];lower=np.flatnonzero(v[:,2]<=.03);rows=[]
        for j in lower:
            p=Vector(world[j]);near,n,face,distance=tree.find_nearest(p)
            highest=tree.ray_cast(Vector((p.x,p.y,110)),Vector((0,0,-1)),160)
            local=tree.ray_cast(p+Vector((0,0,.002)),Vector((0,0,-1)),12)
            rows.append(dict(vertex=int(j),point=list(p),nearest=list(near),distance=distance,signed_nearest=(p-near).dot(n),highest_gap=p.z-highest[0].z,local_down_gap=p.z-local[0].z if local[0] else None))
        outside=[r for r in rows if r['signed_nearest']>.02]
        records.append(dict(id=i,prototype=m.name,location=list(o.location),scale=list(o.scale),samples=len(rows),outside_count=len(outside),max_nearest=max(r['distance'] for r in rows),max_outside_nearest=max([r['distance'] for r in outside],default=0),worst=sorted(outside,key=lambda r:r['distance'],reverse=True)[:8]))
    report=dict(result='CURRENT_ROOT_SOURCE_INSPECTED',pid=os.getpid(),source=str(S),source_sha256=json.loads((P/'source-manifest.json').read_text())['source_sha256'],terrain_exact=True,all822plants_exact=True,types=types,plants=records,clean=not bpy.data.is_dirty,elapsed=time.monotonic()-started)
    (H/'source-inspection.json').write_text(json.dumps(report,indent=2)+'\n')
    return {k:v for k,v in report.items() if k not in ['types','plants']}|dict(plants=[{k:v for k,v in r.items() if k!='worst'} for r in records])

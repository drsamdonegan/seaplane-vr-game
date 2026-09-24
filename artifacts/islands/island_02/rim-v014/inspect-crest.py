"""Read actual baseline terrain faces seen through the fixed native review cameras."""
from pathlib import Path
import hashlib,json,os,runpy
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT=ROOT/'artifacts/islands/island_02/rim-v014'
SOURCE=ROOT/'artifacts/islands/island_02/canopy-v019/DriftwoodCove_Canopy.blend'
SHA='2199fd6b603fe178d826dc1ec92ba9fa709888e74d224b8654b42756e81c53ab'

def run():
    assert not bpy.data.is_dirty
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==SHA
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
    terrain=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('SM_Island02_')]
    assert len(bpy.data.objects)==840 and len(terrain)==18
    G=runpy.run_path(str(ROOT/'artifacts/islands/island_02/rim-v012/geometry.py'))
    A=G['array'];trees=[];guides={}
    for o in terrain:
        v=A(o.data.vertices,'co',3,np.float32);f=A(o.data.loops,'vertex_index',1,np.int32).reshape(-1,3)
        trees.append((o,BVHTree.FromPolygons([Vector(x) for x in v],f.tolist(),all_triangles=True)))
        if o.name in ('SM_Island02_Sector_07','SM_Island02_Sector_08'):
            c,r=G['guides'](v);guides[o.name]=(c,r,f)
    records=[]
    views={'close':{'position':[26,238,67],'target':[0,266,45]},'detail':{'position':[51,210,83],'target':[0,266,44]}}
    for name,view in views.items():
        pos=Vector((view['position'][0],-view['position'][1],view['position'][2]));target=Vector((view['target'][0],-view['target'][1],view['target'][2]))
        rotation=(target-pos).to_track_quat('-Z','Y')
        pixels=[(x,y) for y in range(270,850,65) for x in range(150,1250,75)]
        for x,y in pixels:
            direction=rotation@Vector((2*x/1280-1,(1-2*y/900)*900/1280,-1));direction.normalize();hits=[]
            for o,bvh in trees:
                inv=o.matrix_world.inverted();p,n,face,d=bvh.ray_cast(inv@pos,inv.to_3x3()@direction,1000)
                if p is not None:hits.append(((o.matrix_world@p-pos).length,o,p,n,face))
            if not hits:continue
            d,o,p,n,face=min(hits,key=lambda q:q[0]);poly=o.data.polygons[face]
            row=dict(view=name,pixel=[x,y],mesh=o.name,position=list(p),normal=list(n),material_index=poly.material_index,face=face,distance_m=d)
            if o.name in guides:
                c,r,f=guides[o.name];row.update(columns=c[f[face]].tolist(),rows=r[f[face]].tolist())
            records.append(row)
    result=dict(result='BASELINE_VISIBLE_CREST_INSPECTED',pid=os.getpid(),source_sha256=SHA,objects=840,plants=822,dirty=bpy.data.is_dirty,horizontal_fov_deg=90,source_camera_lens_mm=18,sensor_width_mm=36,views=views,rays=records)
    (OUT/'visible-crest-inspection.json').write_text(json.dumps(result,indent=2)+'\n')
    selected=[r for r in records if 'columns' in r and r['material_index']==2]
    return dict(result=result['result'],pid=result['pid'],objects=840,dirty=result['dirty'],rays=len(records),selected_ground_hits=len(selected),samples=selected[::max(1,len(selected)//15)],path=str(OUT/'visible-crest-inspection.json'))

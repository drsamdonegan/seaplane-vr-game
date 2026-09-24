"""Measure actual inner-wall continuity on either side of section joins."""
from pathlib import Path
import bpy,numpy as np,json,math,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OUT=Path(__file__).parent;ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
def snapshot():
    rows=[];deps=bpy.context.evaluated_depsgraph_get()
    for index in range(3,12):
        a=bpy.data.objects[f'SM_Island02_Sector_{index:02d}'];b=bpy.data.objects[f'SM_Island02_Sector_{index+1:02d}']
        v=a.data.vertices[144*232+5].co;theta=math.atan2(-v.y-161.16,v.x)
        trees=[BVHTree.FromObject(o,deps) for o in (a,b)];height=min(a.data.vertices[144*232+132].co.z,b.data.vertices[132].co.z)
        profile=[]
        for z in np.r_[np.arange(.4,10,.12),np.arange(10,height-1,.35)]:
            hitrows=[]
            for tree,offset in zip(trees,[-1e-5,1e-5]):
                t=theta+offset;direction=Vector((math.cos(t),-math.sin(t),0));p,n,face,d=tree.ray_cast(Vector((0,-161.16,float(z))),direction,160)
                hitrows.append(dict(radius_m=d,normal=list(n),face=face) if p is not None else None)
            if all(hitrows):
                dot=np.clip(np.dot(hitrows[0]['normal'],hitrows[1]['normal']),-1,1)
                profile.append(dict(z_m=float(z),radial_gap_m=abs(hitrows[0]['radius_m']-hitrows[1]['radius_m']),normal_angle_degrees=math.degrees(math.acos(dot)),hits=hitrows))
        assert profile
        worst=sorted(profile,key=lambda r:r['radial_gap_m'],reverse=True)[:5]
        rows.append(dict(between=[index,index+1],maximum_gap_m=max(r['radial_gap_m'] for r in profile),p95_gap_m=float(np.percentile([r['radial_gap_m'] for r in profile],95)),worst=worst,profile=profile))
    return rows
def run():
    candidate=OUT/'DriftwoodCove_CliffFoot.blend';parent=ROOT/'artifacts/islands/island_02/canopy-v021/DriftwoodCove_Canopy.blend'
    assert Path(bpy.data.filepath).resolve()==candidate.resolve() and not bpy.data.is_dirty
    result={'candidate':snapshot()}
    try:
        bpy.ops.wm.open_mainfile(filepath=str(parent),use_scripts=False,load_ui=False);result['retained']=snapshot()
    finally:bpy.ops.wm.open_mainfile(filepath=str(candidate),use_scripts=False,load_ui=False)
    (OUT/'join-inspection.json').write_text(json.dumps(result,indent=2)+'\n')
    return {key:[{k:v for k,v in row.items() if k not in ('profile','worst')} for row in rows] for key,rows in result.items()}

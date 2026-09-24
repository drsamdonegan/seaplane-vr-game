from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,os
from mathutils.bvhtree import BVHTree
from mathutils import Vector
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game');S=H.with_name('shore-foot-v002')/'DriftwoodCove_ShoreFoot.blend'
def run():
    assert os.getpid()==14668 and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve()
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];m=bpy.data.objects['SM_Island02_Continuous69'].data;v=arr(m.vertices,'co',3,np.float32);f=arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3);bvh=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True);rows=[]
    for zone,ys,lo,hi in [('inner',[151,164.5,178.5,193,203],37,53),('outer',[147,156,164,174,186],90,116)]:
        for y in ys:
            points=[]
            for x in np.arange(lo,hi,.1):
                hit,n,i,d=bvh.ray_cast(Vector((float(x),-y,200)),Vector((0,0,-1)),255)
                if hit is not None and -6.5<hit.z<0:points.append(dict(x=round(float(x),3),z=hit.z,normal=[n.x,-n.y,n.z]))
            rows.append(dict(zone=zone,y=y,points=points))
    assets=[];profile=json.loads((R/'scripts/game/shore_rock_lightmaps.json').read_text())
    try:
        for name in ['SM_ShoreLedge_01','SM_ShoreBoulder_01']:
            p=R/profile['candidate_directory']/(name+'.blend');digest=hashlib.sha256(p.read_bytes()).hexdigest();assert digest==profile['candidate_source_sha256'][name]
            with bpy.data.libraries.load(str(p),link=False) as (src,dst):assert name in src.objects;dst.objects=[name]
            o=dst.objects[0];bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update();m=o.data;a=arr(m.vertices,'co',3,np.float32)
            assets.append(dict(name=name,path=str(p),sha256=digest,vertices=len(m.vertices),triangles=len(m.polygons),bounds=[a.min(0).tolist(),a.max(0).tolist()],matrix=[list(x) for x in o.matrix_world],materials=[x.name for x in m.materials],uv_layers=[x.name for x in m.uv_layers]))
        r=dict(result='SHORE_PROFILES_AND_EXISTING_ROCKS_INSPECTED',pid=os.getpid(),profiles=rows,assets=assets);(H/'profiles-inspection.json').write_text(json.dumps(r,indent=2)+'\n')
        return dict(result=r['result'],assets=assets,profiles=[dict(zone=x['zone'],y=x['y'],samples=len(x['points']),x_range=[x['points'][0]['x'],x['points'][-1]['x']] if x['points'] else None) for x in rows])
    finally:bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty

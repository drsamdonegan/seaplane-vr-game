"""Read-only source2 shelf survey through the owned Blender MCP session."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy,os
from mathutils.bvhtree import BVHTree
from mathutils import Vector
H=Path(__file__).parent;S=H.with_name('shore-foot-v002')/'DriftwoodCove_ShoreFoot.blend'
def run():
    assert os.getpid()==14668 and not bpy.data.is_dirty and not bpy.data.filepath
    with S.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='52dcf230ea41d9a282dc79985481d00f112eb45181210bc54a37ed038506d726'
    bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False)
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;v=arr(m.vertices,'co',3,np.float32);f=arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3);roles=arr(m.polygons,'material_index',1,np.int32);bvh=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
    expected=json.loads((S.parent/'source-readback.json').read_text());assert json.loads(json.dumps(G['signature'](o)))==expected['terrain_signature'];assert runpy.run_path(str(H.with_name('cliff-cage-v067')/'save-study.py'))['plant_snapshot'](G['signature'])==expected['plant_signatures']
    samples=[];grids={}
    for name,xs,ys in [('inner',range(30,76,3),range(145,206,4)),('outer',range(96,151,3),range(140,205,4))]:
        grid=[]
        for y in ys:
            heights=[]
            for x in xs:
                hit,n,i,d=bvh.ray_cast(Vector((x,-y,.4)),Vector((0,0,-1)),55)
                rec=dict(zone=name,xy_native_m=[x,y],hit=None if hit is None else [hit.x,-hit.y,hit.z],normal=None if n is None else [n.x,-n.y,n.z],role=None if i is None else int(roles[i]))
                samples.append(rec);heights.append(None if hit is None else round(hit.z,1))
            grid.append(dict(y=y,z=heights))
        grids[name]=dict(xs=list(xs),rows=grid)
    r=dict(result='SOURCE2_SHORE_SHELF_INSPECTED',pid=os.getpid(),source=str(S),objects=len(bpy.data.objects),matrix=[list(x) for x in o.matrix_world],selected=[x.name for x in bpy.context.selected_objects],terrain_unchanged=True,all822_plants_exact=True,grids=grids,samples=samples)
    (H/'source-inspection.json').write_text(json.dumps(r,indent=2)+'\n');return {k:v for k,v in r.items() if k!='samples'}

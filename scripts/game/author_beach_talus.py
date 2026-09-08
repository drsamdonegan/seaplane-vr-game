"""Blender MCP layout study using unchanged approved shore rock meshes."""
from pathlib import Path
import bpy,gzip,json,math,hashlib
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'artifacts/environment/beach-talus-v1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    source=ROOT/'artifacts/environment/lagoon-reshape-v1/LagoonReshape.blend';pin=sha(source)
    assert Path(bpy.data.filepath)==source and not bpy.data.is_dirty and not OUT.exists()
    cliffs=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('SM_NAV_InteriorCliff_') and '_LOD' not in o.name]
    for o in bpy.data.objects:o.hide_render=o not in cliffs
    raw=json.loads(gzip.decompress((ROOT/'gates/mcp/beach-contact-inspect-1/meshes.json.gz').read_bytes()))
    t=np.array(next(r for r in raw if r['part']=='NavRuntime_SM_NAV_Beach')['source_triangles'])[:,:,:3]*[.01,-.01,.01]
    points=t.reshape(-1,3);faces=np.arange(len(points)).reshape(-1,3)
    tree=BVHTree.FromPolygons(points.tolist(),faces.tolist(),all_triangles=True)
    mesh=bpy.data.meshes.new('NativeBeachContext');mesh.from_pydata(points.tolist(),[],faces.tolist());mesh.update()
    ground=bpy.data.objects.new('NativeBeachContext',mesh);bpy.context.scene.collection.objects.link(ground)
    prototypes={};pins={}
    for name in ['SM_ShoreLedge_01','SM_ShoreBoulder_01']:
        path=ROOT/'artifacts/environment/shore-rocks-v1'/(name+'.blend');pins[name]=sha(path)
        with bpy.data.libraries.load(str(path),link=False) as (src,dst):dst.objects=[name]
        prototypes[name]=dst.objects[0]
    def foot(x):
        hits=[]
        for o in cliffs:
            hit,p,_,_=o.ray_cast(Vector((x,80,2)),Vector((0,1,0)),distance=300)
            if hit:hits.append(p.y)
        assert hits;return min(hits)
    rows=[];banks=[]
    offsets=[(-5,1),(-3.3,1.5),(-1,.8),(1.1,1.3),(3.2,.7),(5,1.8),(-2,4),(2,3.8)]
    for group,centre in enumerate([28,47,65]):
        for i,(dx,retreat) in enumerate(offsets):
            name='SM_ShoreBoulder_01' if i in [2,4] else 'SM_ShoreLedge_01';prototype=prototypes[name]
            o=prototype.copy();o.data=prototype.data;o.name=f'Talus_{group+1:02}_{i+1:02}';bpy.context.scene.collection.objects.link(o)
            scale=[1.12,.84,1.25,1.04,.93,1.18,.72,.81][(i+group)%8]
            yaw=math.radians((i*137+group*71)%360);x=centre+dx;y=foot(x)-retreat
            o.scale=(scale,scale,scale);o.rotation_euler=(0,0,yaw)
            # Open patch boundary must be fully buried. Closed boulders use their bottom.
            edgecounts={}
            for p in o.data.polygons:
                for edge in p.edge_keys:edgecounts[edge]=edgecounts.get(edge,0)+1
            boundary={v for edge,n in edgecounts.items() if n==1 for v in edge}
            localz=max(o.data.vertices[v].co.z for v in boundary) if boundary else min(v.co.z for v in o.data.vertices)
            hit,_,_,_=tree.ray_cast(Vector((x,y,100)),Vector((0,0,-1)),200);assert hit
            z=hit.z-localz*scale-.12;o.location=(x,y,z);o.hide_render=False;bpy.context.view_layer.update()
            world=np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]);assert world[:,0].min()>18 and world[:,0].max()<74
            rows.append(dict(name=o.name,mesh=name,location_blender_m=[x,y,z],yaw_blender_degrees=math.degrees(yaw),scale=scale,bounds_blender_m=[world.min(0).tolist(),world.max(0).tolist()],boundary_vertices=len(boundary),ground_z_m=hit.z))
            banks.append(o)
    clay=bpy.data.materials.new('TalusCompositionClay');clay.use_nodes=True;bs=clay.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.36,.33,.28,1);bs.inputs['Roughness'].default_value=.9
    s=bpy.context.scene;s.view_layers[0].material_override=clay
    camdata=bpy.data.cameras.new('TalusCamera');cam=bpy.data.objects.new('TalusCamera',camdata);s.collection.objects.link(cam);s.camera=cam;cam.location=(79.65,190,2.95);cam.rotation_euler=(Vector((48,190,3))-cam.location).to_track_quat('-Z','Y').to_euler();camdata.lens=22
    lightdata=bpy.data.lights.new('TalusSun','SUN');lightdata.energy=3;light=bpy.data.objects.new('TalusSun',lightdata);s.collection.objects.link(light);light.rotation_euler=(math.radians(28),math.radians(-20),math.radians(-35))
    s.world=bpy.data.worlds.new('TalusWorld');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.65,.75,1,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.45
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=24;s.render.threads_mode='FIXED';s.render.threads=8;s.render.resolution_x=1600;s.render.resolution_y=800;s.render.resolution_percentage=100
    OUT.mkdir(parents=True);bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'BeachTalus.blend'))
    report=dict(source_cycle=1,native_cycle=0,source_sha256=pin,rock_source_sha256=pins,placements=rows,scope='Three landward cliff-foot banks using 24 existing approved rock instances. Geometry and materials unchanged; no wall cladding, stone-patch repair, island scaling or terrain deformation. Source clay only, no native clearance/cost/visual acceptance.')
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2));assert sha(source)==pin
    s.render.filepath=str(ROOT/'gates/beach-composition/talus-clay-1.png');bpy.ops.render.render(write_still=True)
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'BeachTalus.blend'),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty
    return dict(result='TALUS_SOURCE_LAYOUT_SAVED',placements=len(rows),source_sha256=sha(OUT/'BeachTalus.blend'),original_unchanged=sha(source)==pin,render=str(ROOT/'gates/beach-composition/talus-clay-1.png'))

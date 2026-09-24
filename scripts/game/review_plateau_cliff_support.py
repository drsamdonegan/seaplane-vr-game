"""Blender MCP: inspect terrain joins, tree support and paired source views."""
from pathlib import Path
import bpy,bmesh,numpy as np,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/continuation/cliff-mass-v50'

def main(revision=50):
    global OUT
    assert revision in [50,51,52,53,54]
    OUT=ROOT/f'artifacts/environment/continuation/cliff-mass-v{revision}'
    assert Path(bpy.data.filepath).resolve()==(OUT/'CliffMass.blend').resolve() and not bpy.data.is_dirty
    manifest=json.loads((OUT/'manifest.json').read_text());arrays=np.load(OUT/'shape-comparison.npz')
    rows=manifest['meshes'];trees={};boundary={}
    for row in rows:
        for key in ['previous','candidate']:
            obj=bpy.data.objects[row[key]];m=obj.data
            trees[obj.name]=BVHTree.FromPolygons([v.co[:] for v in m.vertices],[f.vertices[:] for f in m.polygons],all_triangles=True)
        obj=bpy.data.objects[row['candidate']];bm=bmesh.new();bm.from_mesh(obj.data);bm.verts.ensure_lookup_table();bm.verts.index_update()
        boundary[obj.name]=sorted({v.index for e in bm.edges if e.is_boundary for v in e.verts});bm.free()
    joins=[]
    for row in rows:
        before=arrays[row['candidate']+'_before'];after=arrays[row['candidate']+'_after']
        for other in rows:
            if row==other:continue
            samples=[]
            for i in boundary[row['candidate']]:
                if np.linalg.norm(after[i]-before[i])<1e-6:continue
                _,_,_,distance=trees[other['previous']].find_nearest(Vector(before[i]))
                if distance>.001:continue
                _,_,_,new_distance=trees[other['candidate']].find_nearest(Vector(after[i]))
                samples.append(dict(vertex=i,source_point=before[i].tolist(),before_m=distance,after_m=new_distance))
            joins.append(dict(source=row['candidate'],target=other['candidate'],count=len(samples),max_after_m=max([x['after_m'] for x in samples],default=0),samples=samples))
    roots=json.loads((ROOT/'gates/environment-art-next/plateau50-visible-tree-roots.json').read_text())['roots'];contacts=[]
    for root in roots:
        p=root['source_point'];hitsets={}
        for phase in ['previous','candidate']:
            hits=[]
            for row in rows:
                hit,point,normal,face=bpy.data.objects[row[phase]].ray_cast(Vector((p[0],p[1],100)),Vector((0,0,-1)),distance=100)
                if hit:hits.append((float(point.z),row[phase]))
            hitsets[phase]=max(hits) if hits else None
        contacts.append(dict(**root,surfaces=hitsets,height_change_m=hitsets['candidate'][0]-hitsets['previous'][0] if all(hitsets.values()) else None))
    review=dict(result='SOURCE_SUPPORT_INSPECTION',joins=joins,tree_contacts=contacts,scope='Deformed shared boundary proximity and old/new source surface heights at actual visible production tree origins. Does not move trees or establish native acceptance.')
    p=OUT/'support-inspection.json';assert not p.exists();p.write_text(json.dumps(review,indent=2)+'\n')
    scene=bpy.context.scene
    for obj in scene.objects:obj.hide_render=True
    for version,name in ([(35,'SM_CliffMass_Cave_R')] if revision in [50,51] else [])+[(27,'SM_CliffMass_Cave_L')]:
        with bpy.data.libraries.load(str(ROOT/f'artifacts/environment/cliff-mass-v{version}/CliffMass.blend'),link=False) as (src,dst):dst.objects=[name]
        obj=dst.objects[0];scene.collection.objects.link(obj);obj.hide_render=False
    clay=bpy.data.materials.new('SupportReviewClay');clay.use_nodes=True;clay.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.45,.42,.36,1);clay.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.85;scene.view_layers[0].material_override=clay
    bpy.ops.mesh.primitive_plane_add(size=1500,location=(0,-300,0));bpy.context.object.hide_render=False
    camera=bpy.data.objects.new('SupportReviewCamera',bpy.data.cameras.new('SupportReviewCamera'));scene.collection.objects.link(camera);scene.camera=camera
    sun=bpy.data.objects.new('SupportReviewSun',bpy.data.lights.new('SupportReviewSun','SUN'));scene.collection.objects.link(sun);sun.data.energy=3;sun.rotation_euler=Vector((.2,.4,-.8)).to_track_quat('-Z','Y').to_euler()
    scene.world=bpy.data.worlds.new('SupportReviewWorld');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.55
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=12;scene.render.threads_mode='FIXED';scene.render.threads=8
    scene.render.resolution_x=1400;scene.render.resolution_y=850;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
    for label,origin,target,lens in [('crown',(65,-370,2),(117,-309,28),28),('outer',(205,-365,2),(160,-298,27),26),('front',(130,-390,3),(132,-298,27),27),('roof',(115,-360,85),(140,-285,34),32)]:
        camera.location=origin;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.lens=lens
        for phase in ['previous','candidate']:
            for row in rows:
                for key in ['previous','candidate']:bpy.data.objects[row[key]].hide_render=key!=phase
            scene.render.filepath=str(OUT/(phase+'-'+label+'.png'));assert not Path(scene.render.filepath).exists();bpy.ops.render.render(write_still=True)
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'CliffMass.blend'),use_scripts=False,load_ui=False)
    return dict(result='SOURCE_SUPPORT_REVIEW_RENDERED',joins=[{k:v for k,v in j.items() if k!='samples'} for j in joins],tree_count=len(contacts),max_abs_tree_surface_change_m=max(abs(r['height_change_m']) for r in contacts if r['height_change_m'] is not None),native_evidence=False)

"""Head interface checks with explicit nominal mating-face evidence."""
import json
import math
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from . import review,head_fit,author

def check(path):
    objects={o['part_id']:o for o in bpy.data.objects if o.get('part_id')}
    deps=bpy.context.evaluated_depsgraph_get();meshes={};trees={}
    def geometry(pid):
        if pid not in meshes:
            obj=objects[pid];ev=obj.evaluated_get(deps);mesh=ev.to_mesh();mesh.calc_loop_triangles()
            meshes[pid]=([obj.matrix_world@v.co for v in mesh.vertices],[tuple(t.vertices) for t in mesh.loop_triangles]);ev.to_mesh_clear()
        return meshes[pid]
    def tree(pid,offset=(0,0,0)):
        key=(pid,tuple(offset))
        if key not in trees:
            verts,tris=geometry(pid);delta=Vector(offset)
            trees[key]=BVHTree.FromPolygons([v+delta for v in verts],tris,all_triangles=True,epsilon=0)
        return trees[key]
    pairs=[];contacts=[];separation=[];motion=[];c=head_fit.config();engine=author.load_config()
    for n in range(1,10):
        p=f'powerplant.cylinder.{n:02d}.';head=p+'head'
        for suffix in ('spark_plug.1','spark_plug.2','intake.valve','exhaust.valve','intake.guide','exhaust.guide'):
            pairs.append((head,p+suffix))
        for tag,r in zip(('intake','exhaust'),engine['cylinder']['valve_head_radii']):
            valve=p+tag+'.valve';seat=p+tag+'.seat';vm=objects[valve].matrix_world
            pairs.append((valve,p+tag+'.guide'))
            axis=vm.to_3x3().col[2].normalized()
            for a,b,offset in ((head,seat,-axis*.0001),(seat,valve,-axis*.0001)):
                hits=len(tree(a).overlap(tree(b,offset)))
                separation.append({'a':a,'b':b,'opening_translation_m':list(offset),'triangle_crossings':hits})
            for lift in (.001,.002,.004,.008):
                for other in (head,seat,p+tag+'.guide'):
                    hits=len(tree(other).overlap(tree(valve,-axis*lift)))
                    motion.append({'moving':valve,'other':other,'valve_opening_m':lift,'triangle_crossings':hits})
            for i in range(8):
                angle=math.tau*(i+.27)/8;direction=Vector((math.cos(angle),math.sin(angle),0))
                # Mid-face point verifies the actual ground conical contact.
                point=vm@(direction*(r-.0015)+Vector((0,0,.0025)))
                distance=tree(seat).find_nearest(point)[3]
                contacts.append({'kind':'valve_seat_face','part':seat,'sample':i,'distance_m':distance,'pass':distance<1e-5})
                radius=(r-.004+r+c['seat_outer_allowance'])/2
                start=vm@(direction*radius+Vector((0,0,c['seat_back']-.0005)))
                hit=tree(head).ray_cast(start,axis,.003)
                gap=hit[3]-.0005 if hit[0] is not None else None
                contacts.append({'kind':'seat_back_support','part':seat,'sample':i,'gap_m':gap,'pass':gap is not None and abs(gap)<2e-6})
        for i in (1,2):
            plug=p+f'spark_plug.{i}';bushing=p+f'spark_plug_bushing.{i}';gasket=p+f'spark_plug_gasket.{i}'
            pm=objects[plug].matrix_world;axis=pm.to_3x3().col[2].normalized()
            pairs.extend([(head,gasket),(plug,bushing)])
            for a,b,offset in ((head,bushing,axis*.0001),(bushing,gasket,axis*.0001),(gasket,plug,axis*.0001)):
                hits=len(tree(a).overlap(tree(b,offset)))
                separation.append({'a':a,'b':b,'opening_translation_m':list(offset),'triangle_crossings':hits})
            for distance in (.001,.005,.015,.030,.060):
                for other in (head,bushing,gasket):
                    hits=len(tree(other).overlap(tree(plug,axis*distance)))
                    motion.append({'moving':plug,'other':other,'withdrawal_m':distance,'triangle_crossings':hits})
            for z,radius,kind in ((c['plug_bushing_bottom'],.0083,'bushing_end_support'),
                                  (c['plug_flange_bottom'],.011,'bushing_flange_support')):
                for j in range(4):
                    angle=math.tau*(j+.3)/4;radial=Vector((radius*math.cos(angle),radius*math.sin(angle),0))
                    start=pm@(radial+Vector((0,0,z+.0005)))
                    hit=tree(head).ray_cast(start,-axis,.003);gap=hit[3]-.0005 if hit[0] is not None else None
                    contacts.append({'kind':kind,'part':bushing,'sample':j,'gap_m':gap,'pass':gap is not None and abs(gap)<2e-6})
            for a,b,z,kind in ((bushing,gasket,0,'bushing_to_washer'),(gasket,plug,c['plug_washer_thickness'],'washer_to_plug')):
                basis=pm.inverted();av=[(basis@v).z for v in geometry(a)[0]];bv=[basis@v for v in geometry(b)[0]]
                # The plug's threaded shank passes through the washer bore.
                if b==plug:bv=[v for v in bv if v.xy.length>.0072]
                gap=min(v.z for v in bv)-max(av)
                contacts.append({'kind':kind,'part':b,'gap_m':gap,'pass':abs(gap)<2e-6})
    review.surface_pairs(pairs,path);result=json.loads(Path(path).read_text())
    result.update(mating_contacts=contacts,opened_interface_checks=separation,motion_samples=motion)
    if not all(r['pass'] for r in contacts) or any(r['triangle_crossings'] for r in separation+motion):result['status']='REVIEW_REQUIRED'
    result['scope']='Direct head/valve/plug/guide and insert/plug surfaces at rest. Intended mating faces are sampled separately; inserts/valves are opened 0.1 mm for crossing checks at those interfaces. Four valve-opening and five plug-withdrawal distances against their immediate receiving parts only. No full valve-train motion, manufacturing interference fit, compression, rated operation or complete service-path acceptance.'
    Path(path).write_text(json.dumps(result,indent=2),encoding='utf-8')
    return {k:v for k,v in result.items() if k!='pairs'}

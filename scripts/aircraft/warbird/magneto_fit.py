"""Native, candidate-specific magneto mounting and sampled removal checks."""
import json
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from . import review


def static_mounts(path):
    objects={o['part_id']:o for o in bpy.data.objects if o.get('part_id')}
    deps=bpy.context.evaluated_depsgraph_get();bounds={};pairs=set();excluded=set()
    def pair(a,b):pairs.add(tuple(sorted((a,b))))
    def exclude(a,b):excluded.add(tuple(sorted((a,b))))
    for side in ('left','right'):
        p='powerplant.ignition.magneto.'+side+'.';a='powerplant.accessory.magneto_'+side+'.'
        for other in (a+'shaft','powerplant.accessory.cover',p+'shaft',p+'housing'):
            pair(p+'mount.drive_adapter',other)
        for i in (1,2):
            pair(p+f'mount_bolt.{i}',p+'housing')
            exclude(p+f'mount_bolt.{i}',p+'mount.spacer' if side=='left' else 'powerplant.accessory.cover')
        if side=='left':
            pair(p+'mount.drive_adapter',p+'impulse.body')
            pair(p+'mount.drive_adapter',p+'mount.spacer')
            for pid in objects:
                if pid.startswith(p) and not pid.startswith(p+'mount.') and '.mount_bolt.' not in pid:
                    pair(p+'mount.spacer',pid)
            for i in (1,2):
                pair(p+f'mount.spacer_bolt.{i}',p+'mount.spacer')
                exclude(p+f'mount.spacer_bolt.{i}','powerplant.accessory.cover')
            exclude(p+'mount.spacer',a+'gasket')
        else:exclude(p+'housing',a+'gasket')
    for pid,obj in objects.items():
        ev=obj.evaluated_get(deps);corners=[obj.matrix_world@Vector(v) for v in ev.bound_box]
        bounds[pid]=([min(v[i] for v in corners) for i in range(3)],
                     [max(v[i] for v in corners) for i in range(3)])
    mag=[pid for pid in objects if pid.startswith('powerplant.ignition.magneto.')]
    external=[pid for pid in objects if pid not in mag];aabb_pairs=0;separated=0
    for pid in mag:
        # Both magnetos also have to fit beside one another.
        targets=external+([p for p in mag if '.magneto.right.' in p] if '.magneto.left.' in pid else [])
        for other in targets:
            aabb_pairs+=1;lo,hi=bounds[pid];olo,ohi=bounds[other]
            if any(hi[i]<olo[i] or lo[i]>ohi[i] for i in range(3)):separated+=1;continue
            pair(pid,other)
    pairs-=excluded
    review.surface_pairs(sorted(pairs),path)
    payload=json.loads(Path(path).read_text(encoding='utf-8'))
    contacts=[]
    for side in ('left','right'):
        p='powerplant.ignition.magneto.'+side+'.';a='powerplant.accessory.magneto_'+side+'.'
        basis=bpy.data.objects[p+'mount'].matrix_world.inverted()
        def zs(pid):
            obj=objects[pid];ev=obj.evaluated_get(deps);mesh=ev.to_mesh()
            values=[(basis@obj.matrix_world@v.co).z for v in mesh.vertices];ev.to_mesh_clear();return values
        mating=[('powerplant.accessory.cover',a+'gasket')]
        if side=='left':mating.extend([(a+'gasket',p+'mount.spacer'),(p+'mount.spacer',p+'mount.upper_gasket'),(p+'mount.upper_gasket',p+'housing')])
        else:mating.append((a+'gasket',p+'housing'))
        for first,second in mating:
            gap=min(zs(second))-max(zs(first))
            contacts.append({'a':first,'b':second,'gap_m':gap,'pass':-1e-7<=gap<=1e-6})
    # Facing the shared casting must also preserve its other two gasket seats.
    basis=bpy.data.objects['powerplant.accessory'].matrix_world.inverted()
    for port in ('oil_pump','generator'):
        first='powerplant.accessory.cover';second='powerplant.accessory.'+port+'.gasket'
        gap=min(zs(second))-max(zs(first))
        contacts.append({'a':first,'b':second,'gap_m':gap,'pass':-1e-7<=gap<=1e-6})
    payload.update(contacts=contacts,external_aabb_pairs=aabb_pairs,external_aabb_separated=separated,
                   excluded_thread_or_gasket_pairs=[list(p) for p in sorted(excluded)])
    if not all(c['pass'] for c in contacts):payload['status']='REVIEW_REQUIRED'
    payload['scope']='Selected drive/fastener interfaces plus bounding-box separation and triangle crossings against external engine parts and the other magneto. Nominal thread contact is excluded; mating gasket planes are listed separately. No containment, operating timing or continuous motion acceptance.'
    Path(path).write_text(json.dumps(payload,indent=2),encoding='utf-8')
    return {k:v for k,v in payload.items() if k!='pairs'}


def service_samples(path):
    objects={o['part_id']:o for o in bpy.data.objects if o.get('part_id')}
    deps=bpy.context.evaluated_depsgraph_get();meshes={};bounds={};trees={}
    for pid,obj in objects.items():
        ev=obj.evaluated_get(deps);mesh=ev.to_mesh();mesh.calc_loop_triangles()
        verts=[obj.matrix_world@v.co for v in mesh.vertices]
        meshes[pid]=(verts,[tuple(t.vertices) for t in mesh.loop_triangles])
        bounds[pid]=([min(v[i] for v in verts) for i in range(3)],
                     [max(v[i] for v in verts) for i in range(3)])
        ev.to_mesh_clear()
    failures=[];samples=[]
    for side in ('left','right'):
        prefix='powerplant.ignition.magneto.'+side+'.'
        direction=bpy.data.objects[prefix[:-1]].matrix_world.to_3x3().col[2].normalized()
        unit=[pid for pid in objects if pid.startswith(prefix) and not pid.startswith(prefix+'mount.')]
        bolts=[pid for pid in unit if '.mount_bolt.' in pid]
        external=[pid for pid in objects if pid not in unit]
        receivers={prefix+'mount.spacer' if side=='left' else 'powerplant.accessory.cover'}
        washers={pid for pid in unit if '.mount_washer.' in pid}
        bolt_obstacles=[pid for pid in objects if pid not in set(bolts)|washers|receivers]
        jobs=[('upper_bolt_withdrawal',bolts,bolt_obstacles,
               [.001,.005,.015,.025,.050,.100,.200,.260]),
              ('unit_detachment',[pid for pid in unit if pid not in bolts],external,
               [.0005,.002,.005,.010,.020,.040,.080,.160,.260])]
        for operation,moving,stationary,offsets in jobs:
            for offset in offsets:
                candidates=0;tested=0;hits=0
                for pid in moving:
                    lo,hi=bounds[pid]
                    for other in stationary:
                        tested+=1;olo,ohi=bounds[other]
                        if any(hi[i]+direction[i]*offset<olo[i] or lo[i]+direction[i]*offset>ohi[i] for i in range(3)):continue
                        candidates+=1
                        for name,z in ((pid,offset),(other,0)):
                            key=(side,name,z)
                            if key not in trees:
                                verts,tris=meshes[name]
                                trees[key]=BVHTree.FromPolygons([v+direction*z for v in verts],tris,all_triangles=True,epsilon=0)
                        crossing=len(trees[(side,pid,offset)].overlap(trees[(side,other,0)]));hits+=crossing
                        if crossing:failures.append({'side':side,'operation':operation,'offset_m':offset,'a':pid,'b':other,'triangle_crossings':crossing})
                samples.append({'side':side,'operation':operation,'offset_m':offset,'pairs':tested,'overlap_candidates':candidates,'triangle_crossings':hits})
    payload={'status':'PASS' if not failures else 'REVIEW_REQUIRED','samples':samples,'failures':failures,
             'scope':'Eight upper-bolt withdrawal and nine whole-unit detachment samples per magneto, including external engine obstacles. Mounting spacer, adapters and gaskets stay on the gearbox. Thread receivers and initial washer contact excluded from bolt tests; spacer lower-fastener paths, continuous sweep, tool/hand clearance and ignition timing not accepted.'}
    Path(path).write_text(json.dumps(payload,indent=2),encoding='utf-8');return payload

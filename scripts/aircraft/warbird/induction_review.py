"""Candidate-specific inlet-pipe fit and sampled service checks."""
import json
import math
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from . import review,induction

PREFIX='powerplant.induction.cylinder.'
def geometry():
    objects={o['part_id']:o for o in bpy.data.objects if o.get('part_id')}
    deps=bpy.context.evaluated_depsgraph_get();data={}
    for pid,obj in objects.items():
        ev=obj.evaluated_get(deps);mesh=ev.to_mesh();mesh.calc_loop_triangles()
        verts=[obj.matrix_world@v.co for v in mesh.vertices];tris=[tuple(t.vertices) for t in mesh.loop_triangles]
        data[pid]={'verts':verts,'tris':tris,'lo':[min(v[i] for v in verts) for i in range(3)],
                   'hi':[max(v[i] for v in verts) for i in range(3)]}
        ev.to_mesh_clear()
    return objects,data

def static(path):
    objects,data=geometry();excluded=set();contact_pairs=[];pairs=set();count=0;separated=0
    def exclude(a,b):excluded.add(tuple(sorted((a,b))))
    for n in range(1,10):
        p=PREFIX+f'{n:02d}.';head=f'powerplant.cylinder.{n:02d}.head'
        for first,second,axis in [(head,p+'head_gasket',(-1,0,0)),(p+'head_gasket',p+'elbow',(-1,0,0)),
                 ('powerplant.rear_joint.housing',p+'packing',(0,0,1)),
                 (p+'packing',p+'follower',(0,0,1)),(p+'follower',p+'gland_nut',(0,0,1))]:
            exclude(first,second);contact_pairs.append((n,first,second,axis))
        for i in (1,2):
            exclude(p+f'head_bolt.{i}',head)
            exclude(p+f'head_washer.{i}',p+'elbow')
            exclude(p+f'head_washer.{i}',p+f'head_bolt.{i}')
        for tag in ('lower','upper'):
            exclude(p+'clamp.'+tag,p+'clamp_screw.'+tag)
            exclude(p+'clamp.'+tag,p+'clamp_washer.'+tag)
            exclude(p+'clamp_screw.'+tag,p+'clamp_washer.'+tag)
    new=[pid for pid in objects if pid.startswith(PREFIX)]
    for pid in new:
        for other in objects:
            if pid==other or (other in new and other<pid):continue
            count+=1;a=data[pid];b=data[other]
            if any(a['hi'][i]<b['lo'][i] or a['lo'][i]>b['hi'][i] for i in range(3)):separated+=1;continue
            pairs.add(tuple(sorted((pid,other))))
    review.surface_pairs(sorted(pairs-excluded),path)
    result=json.loads(Path(path).read_text(encoding='utf-8'));contacts=[]
    for n,a,b,axis in contact_pairs:
        basis=Matrix.Rotation((n-1)*math.tau/9,4,'X')
        av=[basis@v for v in data[a]['verts']];bv=[basis@v for v in data[b]['verts']]
        if b.endswith('.packing'):
            # Shared manifold has nine differently oriented bosses. Restrict to
            # this outlet's footprint before measuring its machined shoulder.
            c=induction.config();av=[v for v in av if abs(v.x-c['manifold_x'])<.0261 and abs(v.y-c['tangent_offset'])<.0261]
        if b.endswith('.gland_nut'):
            # The inner shoulder begins at .274; the threaded skirt extends below.
            c=induction.config();bv=[v for v in bv if ((v.x-c['manifold_x'])**2+(v.y-c['tangent_offset'])**2)**.5<.0259]
        if a.endswith('.head'):
            c=induction.config();av=[v for v in av if abs(v.y-c['tangent_offset'])<c['head_flange_radius'] and abs(v.z-c['head_port_z'])<c['head_flange_radius']]
        direction=Vector(axis)
        gap=min(v.dot(direction) for v in bv)-max(v.dot(direction) for v in av)
        contacts.append({'a':a,'b':b,'gap_m':gap,'pass':-2e-7<=gap<=1e-6})
    result.update(contacts=contacts,aabb_pairs=count,aabb_separated=separated,
                  excluded_nominal_contact_pairs=[list(p) for p in sorted(excluded)])
    if not all(c['pass'] for c in contacts):result['status']='REVIEW_REQUIRED'
    result['scope']='New intake parts against evaluated engine surfaces at rest, with AABB separation before triangle crossings. Named gasket/packing contacts are measured separately. Nominal threaded receivers and washer seats excluded. No containment, flow simulation, flexible deformation or operating acceptance.'
    Path(path).write_text(json.dumps(result,indent=2),encoding='utf-8')
    return {k:v for k,v in result.items() if k!='pairs'}

def service(path):
    objects,data=geometry();trees={};samples=[];failures=[]
    for n in range(1,10):
        p=PREFIX+f'{n:02d}.';root=Matrix.Rotation(-(n-1)*math.tau/9,4,'X')
        removed={pid for pid in objects if pid.startswith(p) and any(s in pid for s in ('.boot','.clamp','.head_bolt.','.head_washer.'))}
        # A flexible sleeve is assumed removed after releasing its clamps.
        # This tests only the resulting rigid part paths, not sleeve peeling.
        for stage,moving,direction,offsets in [('elbow',[p+'elbow'],Vector((-1,0,0)),[.001,.005,.015,.030,.060,.120]),
                    ('riser',[p+'riser'],root.to_3x3()@Vector((0,0,1)),[.001,.005,.015,.025,.040,.080])]:
            absent=removed|set(moving)
            if stage=='elbow':absent.add(p+'head_gasket')
            else:absent|={p+'elbow',p+'head_gasket',p+'gland_nut',p+'packing',p+'follower'}
            others=[pid for pid in objects if pid not in absent]
            for offset in offsets:
                candidates=0;hits=0
                for pid in moving:
                    a=data[pid]
                    for other in others:
                        b=data[other]
                        if any(a['hi'][i]+direction[i]*offset<b['lo'][i] or a['lo'][i]+direction[i]*offset>b['hi'][i] for i in range(3)):continue
                        candidates+=1
                        for name,shift in ((pid,offset),(other,0)):
                            key=(n,stage,name,shift)
                            if key not in trees:trees[key]=BVHTree.FromPolygons([v+direction*shift for v in data[name]['verts']],data[name]['tris'],all_triangles=True,epsilon=0)
                        crossings=len(trees[(n,stage,pid,offset)].overlap(trees[(n,stage,other,0)]));hits+=crossings
                        if crossings:failures.append({'cylinder':n,'operation':stage,'offset_m':offset,'a':pid,'b':other,'triangle_crossings':crossings})
                samples.append({'cylinder':n,'operation':stage,'offset_m':offset,'candidate_pairs':candidates,'triangle_crossings':hits})
    result={'status':'PASS' if not failures else 'REVIEW_REQUIRED','samples':samples,'failures':failures,
            'scope':'Six aft elbow withdrawal and six radial riser withdrawal positions per cylinder, after their retaining hardware and flexible sleeve are removed. No continuous sweep, flexible sleeve deformation, hardware removal, tool/hand access or fluid-system acceptance.'}
    Path(path).write_text(json.dumps(result,indent=2),encoding='utf-8');return result

def bore_samples(path):
    objects,data=geometry();trees={};rows=[];failures=[];c=induction.config()
    x=c['manifold_x'];y=c['tangent_offset'];hz=c['head_port_z']
    end=c['head_face_x']-c['head_gasket_thickness']-c['head_flange_thickness']
    control=[Vector((x,y,c['upper_bend_start'])),Vector((x,y,.455)),Vector((-.200,y,hz)),Vector((end+.0001,y,hz))]
    local=[Vector((x,y,z)) for z in (.220,.235,.250,.270,.292,.305,.315,.320,.325,.340,.360)]
    for i in range(11):
        t=i/10;u=1-t;p0,p1,p2,p3=control
        local.append(u**3*p0+3*u*u*t*p1+3*u*t*t*p2+t**3*p3)
    local.extend(Vector((v,y,hz)) for v in (-.100,-.090,-.075,-.055))
    for n in range(1,10):
        p=PREFIX+f'{n:02d}.';root=Matrix.Rotation(-(n-1)*math.tau/9,4,'X')
        relevant=[pid for pid in objects if pid.startswith(p)]+['powerplant.rear_joint.housing',f'powerplant.cylinder.{n:02d}.head']
        for i,local_point in enumerate(local):
            point=root@local_point;nearest=10;inside=[]
            for pid in relevant:
                d=data[pid]
                if any(point[j]<d['lo'][j]-.040 or point[j]>d['hi'][j]+.040 for j in range(3)):continue
                if pid not in trees:trees[pid]=BVHTree.FromPolygons(d['verts'],d['tris'],all_triangles=True,epsilon=0)
                tree=trees[pid];hit=tree.find_nearest(point)
                if hit[0] is not None:nearest=min(nearest,hit[3])
                # A clear centre must also be outside the solid, not just far
                # from its boundary. Count crossings along a nonaxial ray.
                direction=Vector((.913,.277,.297)).normalized();start=point.copy();crossings=0
                for _ in range(100):
                    h=tree.ray_cast(start,direction,3)
                    if h[0] is None:break
                    crossings+=1;start=h[0]+direction*1e-6
                if crossings%2:inside.append(pid)
            row={'cylinder':n,'station':i,'nearest_solid_m':nearest,'inside_parts':inside,
                 'pass':nearest>=.0175 and not inside}
            rows.append(row)
            if not row['pass']:failures.append(row)
    result={'status':'PASS' if not failures else 'REVIEW_REQUIRED','samples':rows,'failures':failures,
            'minimum_clear_radius_m':min(r['nearest_solid_m'] for r in rows),
            'scope':'26 sampled bore centres per cylinder from the open rear chamber outlet to the head port; nearest evaluated solid distance at least 17.5 mm and ray parity outside material. This does not verify continuous flow area, chamber feed, valve flow, sealing compression or fluid performance.'}
    Path(path).write_text(json.dumps(result,indent=2),encoding='utf-8');return result

def changed_head_region(path):
    """Clip the altered head region before checking its neighbouring parts.

    Raw whole-head checks also flag inherited plug/valve contacts; this result
    must be reported beside those findings, never as whole-head acceptance.
    """
    objects,data=geometry();rows=[];c=induction.config()
    lo=Vector((-.101,c['tangent_offset']-.037,c['head_port_z']-.037))
    hi=Vector((-.062,c['tangent_offset']+.037,c['head_port_z']+.037))
    def clipped(poly):
        for axis in range(3):
            for edge,sign in ((lo[axis],1),(hi[axis],-1)):
                new=[]
                for a,b in zip(poly,poly[1:]+poly[:1]):
                    da=sign*(a[axis]-edge);db=sign*(b[axis]-edge)
                    if da>=0:new.append(a)
                    if (da>=0)!=(db>=0):new.append(a+(b-a)*(da/(da-db)))
                poly=new
                if len(poly)<3:return []
        return poly
    for n in range(1,10):
        prefix=f'powerplant.cylinder.{n:02d}.';pid=prefix+'head'
        root=Matrix.Rotation(-(n-1)*math.tau/9,4,'X');basis=root.inverted()
        verts=[basis@v for v in data[pid]['verts']];cv=[];ct=[]
        for tri in data[pid]['tris']:
            poly=[verts[k] for k in tri]
            if any(max(v[j] for v in poly)<lo[j] or min(v[j] for v in poly)>hi[j] for j in range(3)):continue
            poly=clipped(poly)
            if len(poly)<3:continue
            start=len(cv);cv.extend(root@v for v in poly)
            ct.extend((start,start+k,start+k+1) for k in range(1,len(poly)-1))
        tree=BVHTree.FromPolygons(cv,ct,all_triangles=True,epsilon=0)
        for other in objects:
            if not other.startswith(prefix) or other==pid:continue
            d=data[other];other_tree=BVHTree.FromPolygons(d['verts'],d['tris'],all_triangles=True,epsilon=0)
            crossings=len(tree.overlap(other_tree))
            rows.append({'a':pid,'b':other,'triangle_crossings':crossings})
    failures=[r for r in rows if r['triangle_crossings']]
    result={'status':'PASS' if not failures else 'REVIEW_REQUIRED','pairs':rows,'failures':failures,
            'scope':'Only the intake boss, machined face and receiving-bore region, clipped to the documented local box, against each cylinder component. Whole-head valve/plug intersections also occur in the inherited source and remain unresolved; see baseline-head-neighbour-clearance.json.'}
    Path(path).write_text(json.dumps(result,indent=2),encoding='utf-8')
    return {k:v for k,v in result.items() if k!='pairs'}

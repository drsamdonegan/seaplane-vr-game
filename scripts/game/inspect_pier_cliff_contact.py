"""Native render-buffer intersections at the two disputed cliff-foot contacts."""
import math
import unreal as U
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def xyz(v):return (v.x,v.y,v.z)
def main(B,p,r,out):
 S=B.S
 prior=S.read(B.ROOT/'gates/environment-art-next/native/cliff61-collision-check-1/result.json')
 disputed=[v for v in prior['backing_context'] if not v['agrees']]
 manifest=S.read(B.ROOT/p['collision_rays']);rays=[v for v in manifest['rays'] if any(v['angle']==q['angle'] and v['height_m']==q['height_m'] for q in disputed)]
 S.require(len(rays)==2,'The two recorded contact locations')
 r['render_contacts']=[]
 for actor_id in [127,128,129,130,227,354]:
  actor=U.load_object(None,S.MAP+'.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_'+str(actor_id));c=actor.static_mesh_component;mesh=c.static_mesh
  S.require(c.is_visible() and not c.hidden_in_game,'Visible backing and candidate only')
  pose=c.get_world_transform();local=[(xyz(pose.inverse_transform_location(U.Vector(*v['start']))),xyz(pose.inverse_transform_location(U.Vector(*v['end'])))) for v in rays]
  closest=[None]*len(rays)
  for section in range(mesh.get_num_sections(0)):
   vertices,indices,*_=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section);vs=[xyz(v) for v in vertices]
   for k,(start,end) in enumerate(local):
    direction=sub(end,start)
    for i in range(0,len(indices),3):
     a,b,d=[vs[indices[i+j]] for j in range(3)];e1=sub(b,a);e2=sub(d,a);h=cross(direction,e2);det=dot(e1,h)
     if abs(det)<1e-12:continue
     s=sub(start,a);u=dot(s,h)/det
     if u<0 or u>1:continue
     q=cross(s,e1);v=dot(direction,q)/det
     if v<0 or u+v>1:continue
     t=dot(e2,q)/det
     if 0<=t<=1 and (closest[k] is None or t<closest[k]):closest[k]=t
  for v,t in zip(rays,closest):
   point=[a+(b-a)*t for a,b in zip(v['start'],v['end'])] if t is not None else None
   r['render_contacts'].append(dict(actor_id=actor_id,angle=v['angle'],height_m=v['height_m'],t=t,point_cm=point))
 r['collision_contacts']=[dict(profile=v['profile'],height_m=v['height_m'],actor=v['hit']['actor'],point_cm=v['hit']['impact_point_cm']) for v in disputed]

"""Read actual LOD0 rock intersections with the authored z=0 water plane."""
def run(N,H):
 U=N.U;actors=U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors();selected=[a for a in actors if a.get_actor_label()=='Island02_Continuous69_Diagnostic' or a.get_actor_label().startswith('Island02_CoastalBoulder01_')]
 assert len(selected)==16;assert not (H/'shore-segments.json').exists()
 records=[];total=0;cache={}
 for a in selected:
  c=a.static_mesh_component;m=c.static_mesh;pose=N.pose(c.get_world_transform());tx,ty,tz=pose['location_cm'];qx,qy,qz,qw=pose['quaternion_xyzw'];sx,sy,sz=pose['scale']
  assert abs(qx)<1e-9 and abs(qy)<1e-9 and min(sx,sy,sz)>0
  cosine=1-2*qz*qz;sine=2*qw*qz;segments=[];triangle_count=0
  for section in range(m.get_num_sections(0)):
   key=(m.get_path_name(),section)
   if key not in cache:
    v,t=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,0,section)[:2];cache[key]=([[p.x,p.y,p.z] for p in v],list(t))
   vertices,indices=cache[key];z=[p[2]*sz+tz for p in vertices];triangle_count+=len(indices)//3
   if not z or min(z)>0 or max(z)<0:continue
   def world2(p):
    x,y=p[0]*sx,p[1]*sy;wx,wy=tx+cosine*x-sine*y,ty+sine*x+cosine*y;dx,dy=wx-234000,wy-312000;return [.8*dx-.6*dy,.6*dx+.8*dy]
   for i in range(0,len(indices),3):
    ids=indices[i:i+3];zs=[z[j] for j in ids]
    if min(zs)>=0 or max(zs)<0:continue
    cuts=[]
    for j in range(3):
     ia,ib=ids[j],ids[(j+1)%3];za,zb=z[ia],z[ib]
     if (za<0<=zb) or (zb<0<=za):
      u=-za/(zb-za);pa,pb=vertices[ia],vertices[ib];cuts.append(world2([pa[k]+u*(pb[k]-pa[k]) for k in range(3)]))
    assert len(cuts)==2
    if sum((cuts[0][j]-cuts[1][j])**2 for j in range(2))>1e-10:segments.append(cuts)
  total+=len(segments);records.append(dict(actor=a.get_path_name(),label=a.get_actor_label(),mesh=m.get_path_name(),pose=pose,lod=0,triangles=triangle_count,segments=segments))
 assert all(row['segments'] for row in records)
 result=dict(result='NATIVE_WATERLINE_SEGMENTS_EXTRACTED',plane_world_z_cm=0,coordinates='Island02 local XY cm; origin234000,312000 yaw-36.86989765',actors=records,segment_count=total,scope='Read-only current rendered LOD0 surface intersection; no collision or dynamic wave proof.')
 N.write(H/'shore-segments.json',result);return dict(result=result['result'],actors=len(records),segments=total)

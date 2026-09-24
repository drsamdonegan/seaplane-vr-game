"""Complete connected rear face: unequal beds and bounded terminating fractures."""
from pathlib import Path
import bpy,bmesh,numpy as np,math,json,hashlib
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT=ROOT/'artifacts/islands/island_02/hero-wall-v007'
CONFIG=json.loads((OUT/'hero-config.json').read_text())
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def window(x,a,b,feather):return smooth(a,a+feather,x)*(1-smooth(b-feather,b,x))
def relief(u,z):
 q=CONFIG;warp=np.interp(u,q['lateral_knots_m'],q['bedding_warp_m']);strat_z=z
 out=np.zeros_like(u)
 for bed in q['beds']:
  t=(strat_z-bed['bottom_m'])/(bed['top_m']-bed['bottom_m']);valid=(t>=0)&(t<1)
  offset=np.interp(u,q['lateral_knots_m'],bed['lateral_offset_m'])
  exposure=np.zeros_like(u)
  for a,b,gain in bed['outcrops']:exposure=np.maximum(exposure,gain*window(u,a,b,bed['outcrop_feather_m']))
  out+=valid*exposure*(bed['relief_m']*np.interp(t,q['profile_fraction'],bed['profile'])+offset*np.sin(np.clip(t,0,1)*np.pi))
 for crack in q['fractures']:
  lo,hi=crack['z_m'];t=np.clip((z-lo)/(hi-lo),0,1);centre=crack['u_m']+crack['drift_m']*(t-.5)+q['fracture_edge_gain']*grain(u,z)
  # A narrow tapered wedge ends within the bed stack instead of traversing the full face.
  wedge=np.maximum(0,1-abs(u-centre)/crack['width_m'])
  out+=crack['depth_m']*wedge*window(z,lo,hi,.9)
 for mass in q['macro_panels']:
  a,b=mass['u_m'];lo,hi=mass['z_m'];out-=mass['outset_m']*window(u,a,b,2)*window(z,lo,hi,2.2)
 return out


GRAIN=np.load(OUT/'relief-crop.npz')
def grain(u,z):
 a=GRAIN['fine_radius_m'];scale=CONFIG['grain_scale'];width=float(np.ptp(GRAIN['u_m']))*scale*.5;height=float(np.ptp(GRAIN['z_m']))*scale*.5
 ix=np.floor(u/width).astype(int);iz=np.floor(z/height).astype(int);value=np.zeros_like(u);weight=np.zeros_like(u)
 for dx in (0,1):
  for dz in (0,1):
   cx=ix+dx;cz=iz+dz;fx=(u-cx*width)/width;fz=(z-cz*height)/height;w=(1-abs(fx))*(1-abs(fz))
   code=np.mod(cx*15427+cz*31337,65521);px=(fx*np.where(code%2==0,1,-1)+1)*.5;py=(fz*np.where(code%3==0,-1,1)+1)*.5
   x=np.clip(px*(a.shape[1]-1),0,a.shape[1]-1.00001);y=np.clip(py*(a.shape[0]-1),0,a.shape[0]-1.00001);i=x.astype(int);j=y.astype(int);x-=i;y-=j
   sample=a[j,i]*(1-x)*(1-y)+a[j,i+1]*x*(1-y)+a[j+1,i]*(1-x)*y+a[j+1,i+1]*x*y
   value+=w*sample;weight+=w
 return value/np.maximum(weight,1e-8)*scale*CONFIG['grain_gain']
def bed_samples(count):
 lo,hi=CONFIG['sample_z_range_m'];samples={lo,hi}
 for bed in CONFIG['beds']:
  for t in CONFIG['profile_fraction']:
   z=bed['bottom_m']+t*(bed['top_m']-bed['bottom_m'])
   if lo<z<hi:samples.add(round(z,8))
 values=sorted(samples)
 while len(values)<count:
  widths=np.diff(values);i=int(np.argmax(widths));values.insert(i+1,(values[i]+values[i+1])*.5)
 assert len(values)==count,(len(values),count)
 return np.array(values)


def edge_height(u,reference_z):
 shift=np.zeros_like(u)
 for bed in CONFIG['beds']:
  lo,hi=bed['bottom_m'],bed['top_m'];t=(reference_z-lo)/(hi-lo);valid=(t>=0)&(t<1)
  widths={b['bottom_m']:b['top_m']-b['bottom_m'] for b in CONFIG['beds']}
  low_limit=.2*min([b['top_m']-b['bottom_m'] for b in CONFIG['beds'] if b['bottom_m']==lo or b['top_m']==lo])
  high_limit=.2*min([b['top_m']-b['bottom_m'] for b in CONFIG['beds'] if b['bottom_m']==hi or b['top_m']==hi])
  low=np.clip(grain(u,np.full_like(u,lo))*CONFIG['edge_height_grain_gain'],-low_limit,low_limit);high=np.clip(grain(u,np.full_like(u,hi))*CONFIG['edge_height_grain_gain'],-high_limit,high_limit)
  shift+=valid*((1-t)*low+t*high)
 return shift

def run():
 q=CONFIG;parent=ROOT/q['source_scene'];assert Path(bpy.data.filepath).resolve()==parent.resolve() and not bpy.data.is_dirty
 assert hashlib.sha256(parent.read_bytes()).hexdigest()==q['source_sha256'] and len(bpy.data.objects)==840
 source=OUT/'DriftwoodCove_HeroWall.blend';assert not source.exists()
 records=[];arrays={};changed_names=[];all_shared={};new_shared={}
 for sector in q['target_sectors']:
  name=f'SM_Island02_Sector_{sector:02d}';obj=bpy.data.objects[name];m=obj.data
  ov=np.array([tuple(v.co) for v in m.vertices],np.float64);f=np.array([tuple(p.vertices) for p in m.polygons],np.int32);v=ov.copy();grid=ov[:145*232].reshape(145,232,3)
  xy=grid[:,:,:2]*[1,-1]-q['centre_xy_m'];rr=np.linalg.norm(xy,axis=2);angle=np.arctan2(xy[:,:,1],xy[:,:,0]);u=(angle[:,5]-math.radians(q['chart_angle_deg']))*q['chart_radius_m']
  bottom,top=q['inner_rows'];reference_z=bed_samples(top-bottom+1);t=(reference_z-reference_z[0])/(reference_z[-1]-reference_z[0]);blend=1-smooth(q['lateral_full_width_m']/2-q['edge_transition_m'],q['lateral_full_width_m']/2,abs(u))
  # Redistribute existing rows all the way to the actual rim; the old six-metre
  # upper shoulder quad becomes part of the same adequately sampled rock face.
  Z=grid[:,bottom,2,None]*(1-t)+grid[:,top,2,None]*t
  Z+=(q['bed_dip_m_per_m']*u[:,None]+np.interp(u,q['lateral_knots_m'],q['bedding_warp_m'])[:,None])*np.sin(t*np.pi)
  B=rr[:,bottom,None]*(1-t)+rr[:,top,None]*t
  U=np.broadcast_to(u[:,None],Z.shape)
  R=B+(relief(U,np.broadcast_to(reference_z,Z.shape))+grain(U,Z)*q['surface_relief_multiplier'])*window(t[None,:],0,1,.045)
  Z+=edge_height(U,np.broadcast_to(reference_z,Z.shape))*window(t[None,:],0,1,.045)
  assert np.all(np.diff(Z,axis=1)>0),'Bed order must stay strictly increasing'
  target=np.stack([R*np.cos(angle[:,bottom,None]),-(161.16+R*np.sin(angle[:,bottom,None])),Z],axis=-1)
  original=grid[:,bottom:top+1];altered=original+blend[:,None,None]*(target-original)
  altered[:,0]=original[:,0];altered[:,-1]=original[:,-1]
  newgrid=v[:145*232].reshape(145,232,3);newgrid[:,bottom:top+1]=altered
  changed=np.linalg.norm(v-ov,axis=1)>1e-7;v[~changed]=ov[~changed]
  m.vertices.foreach_set('co',v.astype(np.float32).ravel());m.update()
  # Derive creases from authored relief; old masonry crease flags no longer apply.
  sharp=m.attributes.get('sharp_edge')
  if sharp:
   for e in m.edges:
    if any(changed[i] for i in e.vertices):sharp.data[e.index].value=False
  for poly in m.polygons:
   if any(changed[i] for i in poly.vertices):poly.use_smooth=True
  bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.verts.ensure_lookup_table();bm.verts.index_update();creases=0
  for e in bm.edges:
   if e.is_manifold and any(changed[v.index] for v in e.verts) and e.calc_face_angle(0)>math.radians(35):e.smooth=False;creases+=1
  topology={'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'inconsistent_edges':sum(not e.is_contiguous for e in bm.edges),'zero_area_faces':sum(face.calc_area()<1e-10 for face in bm.faces),'volume_m3':bm.calc_volume(signed=True)}
  assert topology['nonmanifold_edges']==topology['inconsistent_edges']==topology['zero_area_faces']==0 and topology['volume_m3']>0,topology
  bm.to_mesh(m);bm.free();m.update();m.name=name+'_HeroBedsV7'
  nv=np.array([tuple(x.co) for x in m.vertices],np.float32);nf=np.array([tuple(x.vertices) for x in m.polygons],np.int32)
  assert np.array_equal(f,nf)
  for index,(before,after) in enumerate(zip(ov.astype(np.float32),nv)):
   key=before.tobytes()
   if key in new_shared:assert new_shared[key]==after.tobytes(),'Shared point differs'
   new_shared[key]=after.tobytes()
  arrays[name+'_vertices_m']=nv;arrays[name+'_triangles']=nf;arrays[name+'_previous_vertices_m']=ov.astype(np.float32);arrays[name+'_changed']=changed
  record={'name':name,'vertices':len(nv),'triangles':len(nf),'changed_vertices':int(changed.sum()),'max_displacement_m':float(np.max(np.linalg.norm(nv-ov,axis=1))),'topology':topology,'new_crease_edges':creases};records.append(record);changed_names.append(name)
 np.savez_compressed(OUT/'hero-surfaces.npz',**arrays)
 bpy.context.scene['NI_AAA_HERO_WALL']='V3 terminating bed exposures and measured irregular bed edges. Source comparison, not retained.'
 bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True);bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
 for name in changed_names:
  m=bpy.data.objects[name].data;assert np.array_equal(arrays[name+'_vertices_m'],np.array([tuple(x.co) for x in m.vertices],np.float32))
 report={'result':'CONNECTED_HERO_WALL_SOURCE_SAVED','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'config_sha256':hashlib.sha256((OUT/'hero-config.json').read_bytes()).hexdigest(),'author_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'objects':len(bpy.data.objects),'records':records,'readback_exact':True,'shared_points_exact':True,'retention_ready':False}
 (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+chr(10));return report

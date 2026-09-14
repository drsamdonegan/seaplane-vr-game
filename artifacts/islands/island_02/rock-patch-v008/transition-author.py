"""V8: move the rebuilt exterior into the wall macroform; carry measured beds through its transition."""
from pathlib import Path
import bpy,bmesh,numpy as np,math,json,hashlib
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT=ROOT/'artifacts/islands/island_02/rock-patch-v008'
PARENT=ROOT/'artifacts/islands/island_02/rock-patch-v007/DriftwoodCove_RockPatch.blend'
CONFIG={'revision':'rock-patch-v008','foundation':'canopy-v018','geometric_intermediate':'rock-patch-v007','target':'SM_Island02_Sector_08','macro_filter_sigma_m':[2.5,2.0],'profile_u_m':[-2,2],'outer_u_m':[-14,14],'outer_z_m':[8,41],'inner_radius_fade_m':[97,112],'retention_ready':False}
def smoothstep(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def blur(a,sigma,axis):
 radius=int(np.ceil(3*sigma));x=np.arange(-radius,radius+1);kernel=np.exp(-.5*(x/sigma)**2);kernel/=kernel.sum()
 return np.apply_along_axis(lambda row:np.convolve(np.pad(row,radius,mode='edge'),kernel,'valid'),axis,a)
def sample(a,u,z,uq,zq):
 x=np.clip((uq-u[0])/(u[1]-u[0]),0,len(u)-1.000001);y=np.clip((zq-z[0])/(z[1]-z[0]),0,len(z)-1.000001)
 i=x.astype(int);j=y.astype(int);x-=i;y-=j
 return a[j,i]*(1-x)*(1-y)+a[j,i+1]*x*(1-y)+a[j+1,i]*(1-x)*y+a[j+1,i+1]*x*y
def run():
 assert Path(bpy.data.filepath).resolve()==PARENT.resolve() and not bpy.data.is_dirty and len(bpy.data.objects)==840
 assert hashlib.sha256(PARENT.read_bytes()).hexdigest()=='c954cd1be2db2fa4d9d71b97dc493952387dde1f39cbf2c5f718c973c51cdf33'
 a=np.load(OUT/'wall-guide.npz');u=a['u_m'];z=a['z_m'];old=a['canonical_radius_m'];current=a['stitched_radius_m'];U,Z=np.meshgrid(u,z)
 lp=lambda f:blur(blur(f,25,1),20,0)
 macro=lp(old);scan_macro=lp(current);fine=current-scan_macro
 profile=np.mean(fine[:,abs(u)<2],axis=1)
 # Unequal, broken limits follow a shallow dipping fracture band; never a rectangular mask.
 dip=.045*U
 lateral=.55*np.interp(Z,[8,14,18,24,29,34,41],[-.3,.7,-.8,.2,1,-.7,.1])
 core=(1-smoothstep(4.5,8.7,abs(U+lateral)))*smoothstep(14.5,17,Z-dip)*(1-smoothstep(31,34.5,Z-dip))
 outer=(1-smoothstep(10,14,abs(U)))*smoothstep(8,13,Z-dip)*(1-smoothstep(35.5,41,Z-dip))
 beds=np.interp((Z-.03*U).ravel(),z,profile).reshape(Z.shape)
 desired=macro+core*fine+(1-core)*beds
 delta=outer*(desired-current)
 np.savez_compressed(OUT/'displacement-field.npz',u_m=u,z_m=z,delta_radius_m=delta,macro_radius_m=macro,profile_radius_m=profile,core_weight=core,outer_weight=outer)
 obj=bpy.data.objects[CONFIG['target']];m=obj.data;v=np.array([tuple(x.co) for x in m.vertices],np.float64);xy=v[:,:2]*[1,-1]-[0,161.16];r=np.linalg.norm(xy,axis=1)
 uq=(np.arctan2(xy[:,1],xy[:,0])-math.radians(99.875))*84.82524568018049;zq=v[:,2]
 inside=(uq>u[0])&(uq<u[-1])&(zq>z[0])&(zq<z[-1]);d=sample(delta,u,z,uq,zq)*inside*(1-smoothstep(97,112,r))
 changed=abs(d)>1e-7;nv=v.copy();factor=(r+d)/r;nv[:,0]=xy[:,0]*factor;nv[:,1]=-(xy[:,1]*factor+161.16)
 nv[~changed]=v[~changed];m.vertices.foreach_set('co',nv.astype(np.float32).ravel());m.update();m.name=CONFIG['target']+'_BeddedTransitionV8'
 # Original crease flags inside the authored transition describe the superseded coarse blocks.
 sharp=m.attributes.get('sharp_edge');cleared=0
 if sharp:
  for e in m.edges:
   if sharp.data[e.index].value and all(changed[i] for i in e.vertices):sharp.data[e.index].value=False;cleared+=1
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));topology={'vertices':len(bm.verts),'faces':len(bm.faces),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'inconsistent_edges':sum(not e.is_contiguous for e in bm.edges),'zero_area_faces':sum(f.calc_area()<1e-10 for f in bm.faces),'volume_m3':bm.calc_volume(signed=True)}
 assert topology['nonmanifold_edges']==topology['inconsistent_edges']==topology['zero_area_faces']==0 and topology['volume_m3']>0,topology
 bm.to_mesh(m);bm.free();m.update()
 nv=np.array([tuple(x.co) for x in m.vertices],np.float32);f=np.array([tuple(p.vertices) for p in m.polygons],np.int32)
 np.savez_compressed(OUT/'joined-surface.npz',blender_vertices_m=nv,triangles=f,previous_vertices_m=v.astype(np.float32),changed_vertices=changed)
 source=OUT/'DriftwoodCove_RockPatch.blend';assert not source.exists();bpy.context.scene['NI_AAA_ROCK_PATCH']='V8 measured bedding transition. Source comparison only; no native acceptance.'
 bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True);bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
 read=bpy.data.objects[CONFIG['target']].data;assert np.array_equal(nv,np.array([tuple(x.co) for x in read.vertices],np.float32))
 (OUT/'transition-config.json').write_text(json.dumps(CONFIG,indent=2)+'\n')
 report={'result':'V8_SOURCE_TRANSITION_SAVED','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'topology':topology,'objects':len(bpy.data.objects),'changed_vertices':int(changed.sum()),'displacement_range_m':[float(d.min()),float(d.max())],'cleared_superseded_creases':cleared,'readback_exact':True,'retention_ready':False}
 (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');return report

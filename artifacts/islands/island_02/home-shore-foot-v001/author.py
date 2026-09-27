"""Blender MCP: eroded lower shelf, preserving the reviewed upper cliff and seams."""
from pathlib import Path
import bpy,numpy as np,json,os,math,hashlib
from mathutils import Vector,noise
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
H=Path(__file__).parent;P=H.with_name('home-lagoon-geology-v002');SOURCE=H/'HomeShoreFoot.blend'
C=json.loads((H/'config.json').read_text());LOW,HIGH=C['height_band_m']

def smooth(x):
    t=np.clip(x,0,1);return t*t*(3-2*t)

def refine(v,f,m,locked):
    edges,inv=np.unique(np.sort(np.stack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],axis=1).reshape(-1,2),axis=1),axis=0,return_inverse=True)
    q=v[edges];take=(q[:,:,2].min(1)>LOW)&(q[:,:,2].max(1)<HIGH)&(np.linalg.norm(q[:,1]-q[:,0],axis=1)>C['maximum_edge_m'])
    for i in np.flatnonzero(take):
        if tuple(edges[i]) in locked:take[i]=False
    mids=np.full(len(edges),-1,int);mids[take]=len(v)+np.arange(take.sum());v=np.r_[v,q[take].mean(1)];mid=mids[inv.reshape(-1,3)]
    flags=(mid>=0).astype(int);codes=flags[:,0]+2*flags[:,1]+4*flags[:,2];out=[];materials=[]
    patterns={0:[[0,1,2]],1:[[0,3,2],[3,1,2]],2:[[0,1,4],[0,4,2]],4:[[0,1,5],[1,2,5]],3:[[3,1,4],[0,3,2],[3,4,2]],5:[[0,3,5],[3,1,2],[3,2,5]],6:[[5,4,2],[0,1,5],[1,4,5]],7:[[0,3,5],[3,1,4],[5,4,2],[3,4,5]]}
    for code,pattern in patterns.items():
        sel=codes==code;a=np.c_[f[sel],mid[sel]];out.append(a[:,np.array(pattern)].reshape(-1,3));materials.append(np.repeat(m[sel],len(pattern)))
    return v,np.concatenate(out),np.concatenate(materials),int(take.sum())

def make(name,v,f,m):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update();o=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(o)
    for name in ['HomeDryLimestone','HomeSubmergedLimestone']:mesh.materials.append(bpy.data.materials.get(name) or bpy.data.materials.new(name))
    mesh.polygons.foreach_set('use_smooth',np.ones(len(f),bool));mesh.polygons.foreach_set('material_index',m)
    uv=mesh.uv_layers.new(name='UV0World');a=np.arctan2(v[:,1]-52.5,v[:,0]);uvs=np.c_[a*110,v[:,2]]/4;idx=np.empty(len(mesh.loops),int);mesh.loops.foreach_get('vertex_index',idx);uv.data.foreach_set('uv',uvs[idx].ravel())
    return o

def main():
    assert os.getpid()==24124 and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==(P/'HomeLagoonFourWalls.blend').resolve()
    old=bpy.data.objects['HomeLagoon_Rear03_02'];ov=np.array([p.co[:] for p in old.data.vertices]);of=np.array([p.vertices[:] for p in old.data.polygons]);om=np.array([p.material_index for p in old.data.polygons])
    edges,counts=np.unique(np.sort(np.concatenate([of[:,[0,1]],of[:,[1,2]],of[:,[2,0]]]),axis=1),axis=0,return_counts=True);boundary=edges[counts==1];locked=set(map(tuple,boundary));lock=np.unique(boundary)
    v,f,m=ov.copy(),of.copy(),om.copy();steps=[]
    for _ in range(C['subdivide_passes']):
        v,f,m,n=refine(v,f,m,locked);steps.append(n)
        if not n:break
    base=v.copy();weight=smooth((v[:,2]-LOW)/C['fade_m'])*smooth((HIGH-v[:,2])/C['fade_m'])
    # Fade smoothly to exact source seams, avoiding cracks with adjacent walls.
    kd=KDTree(len(lock))
    for i,p in enumerate(ov[lock]):kd.insert(Vector(p),i)
    kd.balance();ids=np.flatnonzero(weight>0)
    dist=np.array([kd.find(Vector(v[i]))[2] for i in ids]);weight[ids]*=smooth(dist/C['fade_m']);nc=C['noise']
    for i in ids:
        x,y,z=base[i];values=[noise.noise_vector(Vector((x*freq,y*freq,offset)))[k] for k,(freq,offset) in enumerate(zip(nc['frequencies'],nc['offsets']))]
        v[i,2]+=weight[i]*(nc['bias_m']+sum(amp*n for amp,n in zip(nc['amplitudes_m'],values)))
    v[lock]=ov[lock]
    assert np.array_equal(v[:len(ov)][(ov[:,2]>=2.5)|(ov[:,2]<=-3)],ov[(ov[:,2]>=2.5)|(ov[:,2]<=-3)])
    assert np.array_equal(v[lock],ov[lock])
    before=np.cross(base[f[:,1]]-base[f[:,0]],base[f[:,2]]-base[f[:,0]])
    # The inherited mesh includes very thin triangles. Limit local relief at
    # those slivers instead of accepting a folded facet or changing the upper wall.
    limited=set()
    for iteration in range(150):
        after=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
        bad=(np.linalg.norm(after,axis=1)<np.maximum(2e-10,.2*np.linalg.norm(before,axis=1)))|((before*after).sum(1)<=0)
        if not bad.any():break
        ids=np.unique(f[bad]);limited.update(ids.tolist());v[ids]=.5*(v[ids]+base[ids])
    assert not bad.any()
    changed=np.any(np.linalg.norm(v[f]-base[f],axis=2)>0,axis=1);area=np.linalg.norm(after,axis=1)*.5
    bad=changed&((area<1e-10)|((before*after).sum(1)<=0));(H/'deformation-check.json').write_text(json.dumps(dict(bad=int(bad.sum()),minimum_area=float(area[changed].min()),minimum_original_area=float(np.linalg.norm(before[changed],axis=1).min()*.5),bad_vertices=base[f[bad]][:20].tolist()),indent=2))
    assert not bad.any()
    e,c=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0,return_counts=True)
    assert c.max()==2 and set(map(tuple,e[c==1]))==locked
    for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
    make('Previous_Rear03',ov,of,om);make('HomeShoreFoot01',v,f,m)
    np.savez_compressed(H/'geometry.npz',vertices=v,triangles=f,materials=m,perimeter=boundary,previous_vertices=ov,previous_triangles=of,previous_materials=om)
    report=dict(result='LOWER_SHELF_REVIEW_PENDING',vertices=len(v),triangles=len(f),subdivision_vertices=steps,limited_vertices=len(limited),limit_iterations=iteration,changed_triangles=int(changed.sum()),maximum_displacement_m=float(np.linalg.norm(v-base,axis=1).max()),seams_exact=len(boundary),upper_above_2_5m_exact=True,deep_below_minus3m_exact=True,minimum_changed_area_m2=float(area[changed].min()))
    (H/'source.json').write_text(json.dumps(report,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE),compress=True);bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False)
    assert not bpy.data.is_dirty;report['source_sha256']=hashlib.sha256(SOURCE.read_bytes()).hexdigest();(H/'source.json').write_text(json.dumps(report,indent=2));return report

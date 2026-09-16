"""Blender MCP: lower side banks while retaining the beach, arch and all plants."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,runpy,os,traceback
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,r):p.write_text(json.dumps(r,indent=2)+'\n')

def run():
    q=json.loads((H/'config.json').read_text());parent=ROOT/q['parent'];target=H/q['candidate']
    assert Path(bpy.data.filepath).resolve()==parent.resolve() and not bpy.data.is_dirty
    assert sha(parent)==q['parent_sha256'] and not target.exists()
    G=runpy.run_path(str(H.parent/'massing-v034/author-qualified-source.py'));a=G['array']
    F=runpy.run_path(str(H/'shore-field.py'))
    def snapshot():
        cache={};r={}
        for o in bpy.data.objects:
            key=o.data.as_pointer()
            if key not in cache:cache[key]=G['signature'](o)
            r[o.name]=dict(cache[key],matrix=[list(x) for x in o.matrix_world])
        return r
    before=snapshot();assert len(before)==840
    names=sorted(n for n in before if n.startswith('SM_Island02_'));assert len(names)==18
    old={};pending={};faces={};roles={}
    for name in names:
        m=bpy.data.objects[name].data;v=a(m.vertices,'co',3,np.float32);f=a(m.loops,'vertex_index',1,np.int32).reshape(-1,3)
        base=np.load(H.parent/'massing-v034'/(name+'.npz'))
        assert np.array_equal(v,base['blender_vertices_m']) and np.array_equal(f,base['triangles'])
        old[name]=v;faces[name]=f;roles[name]=a(m.polygons,'material_index',1,np.int32)
    guide=F['guides']({n:v.astype(float)*[1,-1,1] for n,v in old.items()},q)
    for name,v in old.items():pending[name]=(F['deform'](v.astype(float)*[1,-1,1],q,guide)*[1,-1,1]).astype(np.float32)
    # Preserve coarse/fine boundary coincidence using the exact coarse edge.
    alignments=[]
    for name,col in [('SM_Island02_Sector_06',0),('SM_Island02_Sector_09',144)]:
        v=old[name];n=pending[name];xy=v[:,:2].astype(float)*[1,-1]-q['centre_xy_m']
        theta=np.arctan2(xy[:,1],xy[:,0]);at=abs(np.arctan2(np.sin(theta-theta[col*232]),np.cos(theta-theta[col*232])))<1e-6
        coarse=np.arange(col*232,(col+1)*232)[3:132]
        extra=np.flatnonzero(at&(np.arange(len(v))>=33640)&(v[:,2]>v[coarse[0],2])&(v[:,2]<v[coarse[-1],2]));greatest=0.
        for index in extra:
            j=int(np.clip(np.searchsorted(v[coarse,2],v[index,2])-1,0,len(coarse)-2));lo,hi=coarse[j:j+2]
            t=float((v[index,2]-v[lo,2])/(v[hi,2]-v[lo,2]));expected=v[lo]*(1-t)+v[hi]*t
            assert np.linalg.norm(expected-v[index])<.001
            shifted=(v[index].astype(float)+(n[lo].astype(float)-v[lo])*(1-t)+(n[hi].astype(float)-v[hi])*t).astype(np.float32)
            greatest=max(greatest,float(np.linalg.norm(n[index]-shifted)));n[index]=shifted
        alignments.append(dict(name=name,column=col,vertices=len(extra),maximum_adjustment_m=greatest))
    allold=np.concatenate(list(old.values()));allnew=np.concatenate([pending[n] for n in old])
    unique,index,inverse=np.unique(allold,axis=0,return_index=True,return_inverse=True)
    assert np.array_equal(allnew,allnew[index][inverse]);shared=len(allold)-len(index)
    assert np.array_equal(allold[:,:2],allnew[:,:2])
    protected=(allold[:,2]>=10)|(allold[:,2]<=-8)
    assert np.array_equal(allold[protected],allnew[protected])
    beach=np.linalg.norm((allold[:,:2]*[1,-1]-q['beach_centre_xy_m'])/q['beach_radii_xy_m'],axis=1)<=1
    assert np.array_equal(allold[beach],allnew[beach])
    assert np.array_equal(old['SM_Island02_EntranceArch'],pending['SM_Island02_EntranceArch'])
    assert np.max(abs(allnew-allold))<q['maximum_displacement_m']
    # Retriangulate only closure caps if their low boundary moved. Exterior faces,
    # all material roles and upper terrain stay unchanged.
    closure=runpy.run_path(str(H/'closure.py'));caps={}
    for name in names:
        if '_Sector_' in name and np.any(old[name]!=pending[name]):caps[name]=closure['plan'](bpy.data.objects[name],old[name],pending[name])
    write(H/'proposal-review.json',dict(result='SHORE_COVE_PROPOSAL_VALID',shared_position_comparisons=shared,maximum_displacement_m=float(np.max(abs(allnew-allold))),xy_exact=True,beach_ellipse_exact=True,arch_exact=True,upper10m_exact=True,deep_minus8m_exact=True,boundary_alignments=alignments,closures={n:p['records'] for n,p in caps.items()}))
    records=[]
    try:
        for name in names:
            o=bpy.data.objects[name];v=old[name];n=pending[name];changed=bool(np.any(v!=n))
            if name in caps:closure['apply'](o,v,n,caps[name])
            elif changed:o.data.vertices.foreach_set('co',n.ravel());o.data.update()
            m=o.data;f=a(m.loops,'vertex_index',1,np.int32).reshape(-1,3)
            assert np.array_equal(a(m.polygons,'material_index',1,np.int32),roles[name])
            bm=bmesh.new();bm.from_mesh(m);closed=all(e.is_manifold and e.is_contiguous for e in bm.edges);volume=bm.calc_volume(signed=True);area=min(p.calc_area() for p in bm.faces);bm.free()
            assert closed and volume>0 and area>1e-10,(name,closed,volume,area)
            np.savez_compressed(H/(name+'.npz'),before_vertices=v,blender_vertices_m=n,triangles=f,before_triangles=faces[name],roles=roles[name])
            records.append(dict(name=name,changed=changed,vertices=len(v),triangles=len(f),closed=closed,volume_m3=volume,minimum_triangle_area_m2=area,maximum_displacement_m=float(np.max(abs(n-v))),changed_vertices=int(np.any(n!=v,axis=1).sum()),changed_cap_triangles=int(np.any(f!=faces[name],axis=1).sum())))
        bpy.context.view_layer.update();after=snapshot()
        assert all(before[n]==after[n] for n in before if not n.startswith('SM_Island02_'))
        assert all(before[n]['matrix']==after[n]['matrix'] for n in before)
        assert before['SM_Island02_EntranceArch']==after['SM_Island02_EntranceArch']
        bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
        bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
        assert not bpy.data.is_dirty and snapshot()==after and sha(parent)==q['parent_sha256']
        write(H/'source-before.json',before);write(H/'source-readback.json',after)
        report=dict(result='SHORE_COVE_SOURCE_SAVED_REOPENED',pid=os.getpid(),source_sha256=sha(target),parent_sha256=q['parent_sha256'],objects=840,plants=822,all822_plants_exact=True,all840_poses_exact=True,xy_exact=True,arch_exact=True,protected_beach_exact=True,upper10m_exact=True,shared_position_comparisons=shared,records=records,author_sha256=sha(Path(__file__)),field_sha256=sha(H/'shore-field.py'),config_sha256=sha(H/'config.json'),retained=False)
        write(H/'manifest.json',report);return {k:v for k,v in report.items() if k!='records'}
    except Exception:
        write(H/'author-failure.json',dict(error=traceback.format_exc(),records=records))
        bpy.ops.wm.open_mainfile(filepath=str(parent),use_scripts=False,load_ui=False)
        raise

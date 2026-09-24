"""Blender MCP: connected island composition and supported approved canopy instances."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,runpy,math,os,copy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,r):p.write_text(json.dumps(r,indent=2)+'\n')

def run():
    q=json.loads((H/'config.json').read_text());parent=ROOT/q['parent'];target=H/q['candidate']
    assert Path(bpy.data.filepath).resolve()==parent.resolve() and not bpy.data.is_dirty
    assert sha(parent)==q['parent_sha256'] and not target.exists()
    G=runpy.run_path(str(H.parent/'massing-v033/author-qualified-source.py'));a=G['array']
    F=runpy.run_path(str(H/'shape-field.py'));deform=lambda p:F['deform'](p,q)
    jac=F['sampled_jacobian'](q);assert jac['minimum']>=q['minimum_sampled_horizontal_jacobian']
    def snapshot():
        cache={};r={}
        for o in bpy.data.objects:
            key=o.data.as_pointer()
            if key not in cache:cache[key]=G['signature'](o)
            r[o.name]=dict(cache[key],matrix=[list(x) for x in o.matrix_world])
        return r
    before=snapshot();assert len(before)==840
    names=sorted(o.name for o in bpy.data.objects if o.name.startswith('SM_Island02_'));assert len(names)==18
    original={};pending={};faces={};roles={}
    for name in names:
        m=bpy.data.objects[name].data;v=a(m.vertices,'co',3,np.float32);f=a(m.loops,'vertex_index',1,np.int32).reshape(-1,3)
        base=np.load(H.parent/'massing-v033'/(name+'.npz'))
        assert np.array_equal(v,base['blender_vertices_m']) and np.array_equal(f,base['triangles'])
        original[name]=v;faces[name]=f;roles[name]=a(m.polygons,'material_index',1,np.int32)
        pending[name]=(deform(v.astype(float)*[1,-1,1])*[1,-1,1]).astype(np.float32)
    # Additional vertices on two refined/coarse joins must follow the same coarse
    # edge, even under nonlinear deformation. Preserve their original tiny residual.
    alignments=[]
    for name,col in [('SM_Island02_Sector_06',0),('SM_Island02_Sector_09',144)]:
        v=original[name];n=pending[name];xy=v[:,:2].astype(float)*[1,-1]-[0,161.16]
        theta=np.arctan2(xy[:,1],xy[:,0]);at=abs(np.arctan2(np.sin(theta-theta[col*232]),np.cos(theta-theta[col*232])))<1e-6
        coarse=np.arange(col*232,(col+1)*232)[3:132]
        extra=np.flatnonzero(at&(np.arange(len(v))>=33640)&(v[:,2]>v[coarse[0],2])&(v[:,2]<v[coarse[-1],2]))
        greatest=0.
        for index in extra:
            j=int(np.clip(np.searchsorted(v[coarse,2],v[index,2])-1,0,len(coarse)-2));lo,hi=coarse[j:j+2]
            t=float((v[index,2]-v[lo,2])/(v[hi,2]-v[lo,2]));expected=v[lo]*(1-t)+v[hi]*t
            assert np.linalg.norm(expected-v[index])<.001
            shifted=(v[index].astype(float)+(n[lo].astype(float)-v[lo])*(1-t)+(n[hi].astype(float)-v[hi])*t).astype(np.float32)
            greatest=max(greatest,float(np.linalg.norm(n[index]-shifted)));n[index]=shifted
        alignments.append(dict(name=name,column=col,vertices=len(extra),maximum_alignment_adjustment_m=greatest))
    closure=runpy.run_path(str(H/'closure.py'));cap_plans={};before_faces={n:f.copy() for n,f in faces.items()}
    for name in names:
        if 'Sector' in name and np.any(pending[name]!=original[name]):
            cap_plans[name]=closure['plan'](bpy.data.objects[name],original[name],pending[name])
            faces[name]=cap_plans[name]['faces']
    old_all=np.concatenate([original[n] for n in names]);new_all=np.concatenate([pending[n] for n in names])
    unused,index,inverse=np.unique(old_all,axis=0,return_index=True,return_inverse=True)
    assert np.array_equal(new_all,new_all[index][inverse]);shared=len(old_all)-len(index)
    assert np.array_equal(original['SM_Island02_EntranceArch'],pending['SM_Island02_EntranceArch'])
    protected=(abs(old_all[:,0])<=34)&(-old_all[:,1]<=244)&(old_all[:,2]<=18)
    assert np.array_equal(new_all[protected],old_all[protected])
    assert np.max(np.linalg.norm(new_all-old_all,axis=1))<q['maximum_displacement_m']
    assert np.array_equal(new_all[old_all[:,2]<=0,2],old_all[old_all[:,2]<=0,2])
    del old_all,new_all,unused,index,inverse
    # Ground and all plant proposals are resolved before changing Blender data.
    trees=[(n,BVHTree.FromPolygons(pending[n].tolist(),faces[n].tolist(),all_triangles=True)) for n in names]
    def ground(x,y):
        hits=[]
        for name,tree in trees:
            p,n,f,d=tree.ray_cast(Vector((x,-y,110)),Vector((0,0,-1)),150)
            if p is not None:hits.append((p.z,n.z,name))
        return max(hits) if hits else None
    baseplants=json.loads((H.parent/'canopy-v024/manifest.json').read_text());cp=json.loads((H.parent/'canopy-v024/authoring-config.json').read_text());d=cp['distribution']
    plants=copy.deepcopy(baseplants);changes=[];failed=[];roots=[];proposals={}
    radii=sorted(set([.25,.5,1,1.5]+list(np.arange(2,q['maximum_root_search_m']+.01,1))))
    offsets=[(0.,0.)]+[(radius*math.cos(t),radius*math.sin(t)) for radius in radii for t in np.linspace(0,2*math.pi,16,endpoint=False)]
    for old,row in zip(baseplants['placements'],plants['placements']):
        o=bpy.data.objects['Island02_Tree_%04d'%row['id']];oldloc=np.array(old['location_m'],float)
        assert np.max(abs(np.array(o.location)*[1,-1,1]-oldloc))<.0001
        ideal=deform(oldloc);width=q['small_tree_width_multiplier'] if 'small_tree' in row['prototype'] else 1.
        height=q['small_tree_height_multiplier'] if 'small_tree' in row['prototype'] else 1.;choice=None
        for ox,oy in offsets:
            x,y=ideal[:2]+[ox,oy];hit=ground(x,y)
            if not hit or hit[0]<d['minimum_height_m'] or hit[1]<d['minimum_normal_z']:continue
            feet=[ground(x+a,y+b) for a,b in ((.3,0),(-.3,0),(0,.3),(0,-.3))]
            if not all(feet):continue
            relief=max(h[0] for h in feet)-min(h[0] for h in feet)
            if relief>d['maximum_root_relief_m']:continue
            loc=np.array([x,y,hit[0]-d['root_sink_m']]);scale=np.array([width,width,height])
            bounds=loc+(np.array(old['bounds_m'])-oldloc)*scale
            if any(all(bounds[0,a]<=pr['high'][a] and bounds[1,a]>=pr['low'][a] for a in range(3)) for pr in cp['protected_prisms_m']):continue
            choice=(loc,hit,relief,bounds,scale,[ox,oy]);break
        if choice is None:
            failed.append(dict(id=row['id'],ideal_m=ideal.tolist(),initial_hit=ground(*ideal[:2])));continue
        loc,hit,relief,bounds,scale,reseat=choice
        row.update(location_m=loc.tolist(),ground_z_m=hit[0],ground_mesh=hit[2],root_relief_m=relief,bounds_m=bounds.tolist(),scale=(np.array(old['scale'])*scale).tolist(),radius_m=old['radius_m']*width)
        # Keep exact unchanged records and original poses if neither terrain nor crown changes.
        if np.array_equal(ideal,oldloc) and width==height==1 and reseat==[0.,0.] and abs(hit[0]-old['ground_z_m'])<.0001:
            row.clear();row.update(copy.deepcopy(old))
        else:
            changes.append(dict(id=row['id'],before=old,after=copy.deepcopy(row),delta_m=(np.array(row['location_m'])-oldloc).tolist(),scale_multiplier=scale.tolist(),root_reseat_xy_m=reseat))
            proposals[o.name]=(np.array(row['location_m'])*[1,-1,1],np.array(row['scale']))
        roots.append(dict(id=row['id'],normal_z=hit[1],root_relief_m=relief,reseat_xy_m=reseat))
    write(H/'proposal-review.json',dict(result='SHAPE_PROPOSALS_VALID' if not failed else 'SHAPE_PROPOSAL_ROOT_FAILURE',jacobian=jac,failed_roots=failed,roots=roots,proposed_plant_changes=len(changes),boundary_alignments=alignments))
    assert not failed,failed
    # Scene mutation starts only after complete geometry/plant proposal inspection.
    records=[]
    for name in names:
        o=bpy.data.objects[name];m=o.data;v=original[name];n=pending[name];changed=bool(np.any(v!=n))
        if name in cap_plans:
            closure['apply'](o,v,n,cap_plans[name]);m=o.data
        elif changed:m.vertices.foreach_set('co',n.ravel());m.update()
        assert np.array_equal(a(m.loops,'vertex_index',1,np.int32).reshape(-1,3),faces[name])
        assert np.array_equal(a(m.polygons,'material_index',1,np.int32),roles[name])
        bm=bmesh.new();bm.from_mesh(m);closed=all(e.is_manifold and e.is_contiguous for e in bm.edges);volume=bm.calc_volume(signed=True);area=min(f.calc_area() for f in bm.faces);bm.free()
        assert closed and volume>0 and area>1e-10,(name,closed,volume,area)
        np.savez_compressed(H/(name+'.npz'),before_vertices=v,blender_vertices_m=n,triangles=faces[name],before_triangles=before_faces[name],roles=roles[name])
        dry=n[n[:,2]>0]*[1,-1,1]
        records.append(dict(name=name,changed=changed,vertices=len(v),triangles=len(faces[name]),closed=closed,volume_m3=volume,minimum_triangle_area_m2=area,maximum_displacement_m=float(np.linalg.norm(n-v,axis=1).max()),dry_bounds_m=[dry.min(0).tolist(),dry.max(0).tolist()] if len(dry) else None))
    for name,(loc,scale) in proposals.items():
        o=bpy.data.objects[name];o.location=loc;o.scale=scale
    bpy.context.view_layer.update();after=snapshot()
    for name in before:
        if name.startswith('Island02_Tree_'):
            assert {k:v for k,v in before[name].items() if k!='matrix'}=={k:v for k,v in after[name].items() if k!='matrix'}
            if name not in proposals:assert before[name]==after[name]
        else:assert before[name]['matrix']==after[name]['matrix']
    assert before['SM_Island02_EntranceArch']==after['SM_Island02_EntranceArch']
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and snapshot()==after and sha(parent)==q['parent_sha256']
    digest=sha(target);plants.update(result='SHAPE_CANOPY_PROPOSALS_SAVED',source=str(target),source_sha256=digest,changes=changes,failed_roots=[],count=822)
    write(H/'plant-manifest.json',plants);write(H/'source-readback.json',after)
    r=dict(result='LAGOON_SHAPE_SOURCE_SAVED_REOPENED',pid=os.getpid(),source_sha256=digest,parent_sha256=q['parent_sha256'],objects=840,plants=822,plant_changes=len(changes),approved_plant_meshes_materials_exact=True,arch_exact=True,central_low_corridor_exact=True,submerged_z_exact=True,shared_position_comparisons=shared,boundary_alignments=alignments,jacobian=jac,records=records,author_sha256=sha(Path(__file__)),field_sha256=sha(H/'shape-field.py'),config_sha256=sha(H/'config.json'),retained=False)
    write(H/'manifest.json',r)
    return {k:v for k,v in r.items() if k!='records'}

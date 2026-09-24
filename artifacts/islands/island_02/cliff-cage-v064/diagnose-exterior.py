"""Diagnose exact internal cap pairs and the connected exterior of the broad arc."""
from pathlib import Path
import bpy,numpy as np,json,runpy,os,time,gc,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;S=H.with_name('cliff-cage-v063')
def arr(c,a,w,dtype):
    x=np.empty(len(c)*w,dtype);c.foreach_get(a,x);return x.reshape(-1,w)
def write(n,x):(H/n).write_text(json.dumps(x,indent=2)+'\n')
def run():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==(S/'DriftwoodCove_CliffCage.blend').resolve()
    started=time.monotonic();refs=[];verts=[];faces=[];owner=[];sourceface=[];offset=0;names=[];root_trees=[];rawrows=[]
    for o in bpy.data.objects:
        if not o.name.startswith('SM_Island02_'):continue
        ref=arr(o.data.vertices,'co',3,np.float32);f=arr(o.data.loops,'vertex_index',1,np.int32).reshape(-1,3)
        root_trees.append((o.name,BVHTree.FromPolygons([Vector(p) for p in ref],f.tolist(),all_triangles=True),ref,f))
        if o.name not in ['SM_Island02_Sector_%02d'%i for i in range(3,14)]:continue
        path=H/('scan-beds-'+o.name+'.npz');d=np.load(path);assert np.array_equal(ref,d['reference_vertices']) and np.array_equal(f,d['triangles'])
        used=np.unique(f);lookup=np.full(len(ref),-1,np.int32);lookup[used]=np.arange(len(used));refs.append(ref[used]);verts.append(d['vertices'][used]);faces.append(lookup[f]+offset);owner.append(np.full(len(f),len(names),np.int32));sourceface.append(np.arange(len(f),dtype=np.int32));offset+=len(used);names.append(o.name)
    concatenated=np.concatenate(refs);ref,ids,inv=np.unique(concatenated,axis=0,return_index=True,return_inverse=True);new=np.concatenate(verts)[ids];assert np.array_equal(new[inv],np.concatenate(verts))
    f=inv[np.concatenate(faces)];owners=np.concatenate(owner);origfaces=np.concatenate(sourceface);key=np.sort(f,axis=1);uk,ui,counts=np.unique(key,axis=0,return_inverse=True,return_counts=True);assert counts.max()==2
    duplicate=counts[ui]==2;by_pair={};removed=[]
    order=np.argsort(ui[duplicate]);dupids=np.flatnonzero(duplicate)[order].reshape(-1,2)
    for a,b in dupids:
        assert owners[a]!=owners[b] and abs(int(owners[a])-int(owners[b]))==1
        va=ref[f[a]];vb=ref[f[b]];na=np.cross(va[1]-va[0],va[2]-va[0]);nb=np.cross(vb[1]-vb[0],vb[2]-vb[0]);assert np.dot(na,nb)<0
        pair=names[owners[a]]+'/'+names[owners[b]];by_pair[pair]=by_pair.get(pair,0)+1;removed.append([int(a),int(b)])
    exterior=f[~duplicate];topology=runpy.run_path(str(H.with_name('cliff-cage-v055')/'grid-study-v2.py'))['topology'](exterior)
    np.savez_compressed(H/'exterior-union.npz',reference_vertices=ref,scan_vertices=new,triangles=exterior,source_mesh=owners[~duplicate],source_face=origfaces[~duplicate],removed_union_faces=np.array(removed,np.int32),all_triangles=f,all_source_mesh=owners,all_source_face=origfaces)
    support={};placements=json.loads((H.with_name('canopy-v026')/'manifest.json').read_text())['placements']
    for plant in placements:
        x,y,z=plant['location_m']
        for dx,dy in [(0,0),(.3,0),(-.3,0),(0,.3),(0,-.3)]:
            found=[]
            for name,tree,v,ff in root_trees:
                hit,n,face,dist=tree.ray_cast(Vector((x+dx,-y-dy,110)),Vector((0,0,-1)),150)
                if hit is not None:found.append((hit.z,name,face))
            high=max(a[0] for a in found)
            for zhit,name,face in found:
                if abs(zhit-high)<1e-4:support.setdefault(name,set()).add(face)
    frozen=[];rootrecords=[]
    for name,tree,v,ff in root_trees:
        if name not in support:continue
        ids=np.array(sorted(support[name]),np.int32);points=v[np.unique(ff[ids])];frozen.append(points);rootrecords.append(dict(name=name,faces=ids.tolist(),vertices=len(points)))
    rootpoints=np.unique(np.concatenate(frozen),axis=0);np.savez_compressed(H/'root-support-points.npz',vertices=rootpoints);write('root-support-faces.json',dict(result='CANONICAL63_ACTUAL_ROOT_FACES',placements=822,probes=4110,records=rootrecords,unique_support_vertices=len(rootpoints)))
    root_trees.clear();gc.collect();result=dict(result='INTERNAL_CAP_EXTERIOR_DIAGNOSIS',pid=os.getpid(),names=names,removed_opposite_pairs=len(removed),removed_by_interface=by_pair,exterior_triangles=len(exterior),topology=topology,root_support_vertices=len(rootpoints),source63_clean=not bpy.data.is_dirty,source_saved=False,native_accepted=False)
    write('exterior-progress.json',dict(result,stage='finite_screen',elapsed=time.monotonic()-started))
    if not topology['not_two'] and not topology['bad_winding']:
        screen=runpy.run_path(str(H.with_name('cliff-cage-v052')/'collision-refine.py'))['screen']
        for label,v in [('baseline63',ref),('scan-beds',new)]:
            hits,tested=screen(v,exterior);result[label]=dict(proper_intersections=hits,count=len(hits),nonadjacent_pairs_tested=tested);write('exterior-progress.json',dict(result,stage=label,elapsed=time.monotonic()-started))
    result['elapsed']=time.monotonic()-started;write('exterior-diagnosis.json',result)
    return {k:v for k,v in result.items() if k not in ['baseline63','scan-beds']}|{label:dict(count=result[label]['count'],tested=result[label]['nonadjacent_pairs_tested']) for label in ['baseline63','scan-beds'] if label in result}

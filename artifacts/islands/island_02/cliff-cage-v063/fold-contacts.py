"""Fresh native-query expectations across the five interpolation blend boundaries."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
    source=H/'DriftwoodCove_CliffCage.blend';manifest=json.loads((H/'manifest.json').read_text());export=json.loads((H/'export-manifest.json').read_text());rays=json.loads((H/'source-contact-rays.json').read_text())
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==manifest['source_sha256']==export['source_sha256']==rays['source_sha256']
    target=H/'fold-contact-proof.json';assert not target.exists()
    folds=json.loads((H/'config.json').read_text())['fold_collars']['folds'];trees=[(o.name,BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())) for o in bpy.data.objects if o.name.startswith('SM_Island02_')];assert len(trees)==18
    fields=[]
    for sector in ['04','05']:
        name='SM_Island02_Sector_'+sector;d=np.load(H/(name+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];xyz=v[f].astype(float);centres=xyz.mean(1);cross=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]);area=np.linalg.norm(cross,axis=1)/2;normal=cross/(area[:,None]*2)
        fields.append((name,d['roles'],centres,normal,area))
    added=[];coverage=[];attempts=[]
    for index,fold in enumerate(folds):
        lo=np.array(fold['inner_min_yz']);hi=np.array(fold['inner_max_yz']);eligible=[]
        for name,roles,c,n,area in fields:
            y=-c[:,1];z=c[:,2];distance=np.maximum.reduce([lo[0]-y,y-hi[0],lo[1]-z,z-hi[1],np.zeros(len(y))])
            ids=np.flatnonzero((distance>.04)&(distance<fold['fade_m']-.04)&(c[:,0]<65)&(area>1e-5)&(n[:,0]<-.1))
            for face in ids:eligible.append((float(y[face]),float(z[face]),name,int(face),int(roles[face]),c[face],n[face]))
        eligible.sort(key=lambda x:(x[0],x[1]));assert eligible;count=0
        for j in np.linspace(0,len(eligible)-1,min(96,len(eligible))).astype(int):
            y,z,name,face,role,p,n=eligible[j];point=Vector(p);normal=Vector(n);start=point+normal*.4;end=point-normal*.4;hits=[]
            for mesh,tree in trees:
                hit,hn,hf,distance=tree.ray_cast(start,-normal,.8)
                if hit is not None:hits.append((distance,mesh,hit,hf))
            first=min(hits,key=lambda x:x[0]) if hits else None;ok=bool(first and first[1]==name and (first[2]-point).length<.002)
            attempts.append(dict(fold=index,selected_mesh=name,selected_face=face,selected_surface_first=ok,first_mesh=first[1] if first else None,first_face=first[3] if first else None))
            if not ok:continue
            _,mesh,hit,hf=first;added.append(dict(label=f'interpolation63-fold{index}-{count}',mesh=mesh,material_slot=role,start_m=[start.x,-start.y,start.z],end_m=[end.x,-end.y,end.z],hit_m=[hit.x,-hit.y,hit.z],source_triangle=hf,region='fold_transition',fold=index));count+=1
            if count==12:break
        assert count==12,(index,count);coverage.append(dict(fold=index,rays=count,candidate_faces=len(eligible)))
    result=dict(result='INTERPOLATION63_FOLD_TRANSITION_FIRST_HITS',source_sha256=manifest['source_sha256'],rays=added,attempts=attempts,coverage=coverage,all_source_meshes=18)
    target.write_text(json.dumps(result,indent=2)+'\n');rays['rays']+=added
    for row in rays['coverage']:row['rays']+=sum(x['mesh']==row['mesh'] for x in added)
    rays['fold_contact_proof_sha256']=sha(target);(H/'source-contact-rays.json').write_text(json.dumps(rays,indent=2)+'\n');export['contacts_sha256']=sha(H/'source-contact-rays.json');(H/'export-manifest.json').write_text(json.dumps(export,indent=2)+'\n')
    return dict(result=result['result'],new_rays=len(added),total_rays=len(rays['rays']),coverage=coverage)

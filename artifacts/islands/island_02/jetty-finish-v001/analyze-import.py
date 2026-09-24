"""Check the actual imported triangles, UVs and corner normals against source and baseline."""
from pathlib import Path
from itertools import permutations
import hashlib, json
import numpy as np
from scipy.spatial import cKDTree

H=Path(__file__).parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
old=json.loads((H/'native-inspection.json').read_text())
old=next(row for key,row in old['components'].items() if key.endswith('.FloatingDeck'))
new=json.loads((H/'pending-import.json').read_text())
source=np.load(H/'SM_Island02_FloatingJetty.npz')
srcpos=source['unreal_vertices_cm'][source['triangles']]
srcnorm=source['corner_normals'].reshape(-1,3,3)*np.array([1,-1,1])
srcroles=source['material_indices']
perms=np.array(list(permutations(range(3))))

def corners(section):
    tri=np.array(section['indices']).reshape(-1,3)
    return tuple(np.asarray(section[k])[tri] for k in ['vertices','uvs','normals'])

def match(reference,candidate):
    assert len(reference)==len(candidate)
    distance,index=cKDTree(reference.mean(axis=1)).query(candidate.mean(axis=1))
    assert distance.max()<.002,distance.max()
    assert len(set(index.tolist()))==len(index),'Ambiguous triangle assignment'
    # A cyclic change in triangle start vertex must not look like altered geometry.
    ref=reference[index]
    errors=np.linalg.norm(ref[:,None,:,:]-candidate[:,perms,:],axis=3).max(axis=2)
    perm=perms[errors.argmin(axis=1)]
    maximum=float(errors.min(axis=1).max())
    assert maximum<.002,maximum
    return index,perm,maximum

def ordered(values,perm):return values[np.arange(len(values))[:,None],perm]
def angle(a,b):
    a=a/np.linalg.norm(a,axis=-1,keepdims=True);b=b/np.linalg.norm(b,axis=-1,keepdims=True)
    return np.degrees(np.arccos(np.clip((a*b).sum(axis=-1),-1,1)))

rows=[]
for i,(before,after) in enumerate(zip(old['sections'],new['sections'])):
    op,ou,on=corners(before);ap,au,an=corners(after)
    index,perm,error=match(op,ap)
    uv_error=float(np.abs(ou[index]-ordered(au,perm)).max())
    assert uv_error<.0001,uv_error
    a0=np.cross(op[:,1]-op[:,0],op[:,2]-op[:,0])[index]
    a1=np.cross(ap[:,1]-ap[:,0],ap[:,2]-ap[:,0])
    winding=float(angle(a0,a1).max());assert winding<.02,winding
    src=srcpos[srcroles==i];sn=srcnorm[srcroles==i]
    si,sp,source_error=match(src,ap)
    normal_error=float(angle(sn[si],ordered(an,sp)).max())
    assert normal_error<.9,(i,normal_error)
    delta=angle(on[index],ordered(an,perm))
    if i==0:assert delta.max()<.01,'Wood normals changed'
    rows.append(dict(slot=new['slots'][i],triangles=len(ap),baseline_position_error_cm=error,
        source_position_error_cm=source_error,baseline_uv_error=uv_error,winding_error_deg=winding,
        source_normal_error_deg=normal_error,changed_corners=int((delta>.1).sum()),normal_delta_max_deg=float(delta.max())))
result=dict(result='JETTY_FINISH1_GEOMETRY_UV_NORMALS_VERIFIED',fbx_sha256=sha(H/'SM_Island02_FloatingJetty.fbx'),
    pending_sha256=sha(H/'pending-import.json'),triangles=sum(r['triangles'] for r in rows),sections=rows,
    scope='Bijective triangle matching to the original native mesh and authored source; every UV and corner normal checked. No proof of visual quality or played motion.')
(H/'import-analysis.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))

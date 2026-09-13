"""Independent all-LOD FBX to Unreal readback of the beach profile candidate."""
from pathlib import Path
import gzip,json,hashlib,sys
import numpy as np
from scipy.spatial import cKDTree
import canopy_fbx as F
from verify_pine_material_native import canonical
from verify_shore_shading import layer_values
ROOT=Path(__file__).resolve().parents[2]

def main():
    profile=ROOT/'scripts/game/beach_profile.json';p=json.loads(profile.read_text());source=ROOT/p['source_directory'];rows=[]
    for i in range(6):
        name='SM_NAV_Beach'+('_LOD'+str(i) if i else '') if i<4 else ['COLQ_SM_NAV_Beach','COLV_SM_NAV_Beach'][i-4]
        folder=Path('D:/SeaplaneVR-Authoring/environment-gates/native')/('beachprofile1-read-'+str(i));receipt=json.loads((folder/'result.json').read_text())
        assert receipt['result']=='BEACH_PROFILE_READ_'+str(i)+'_PASS'
        file=source/(name+'.fbx');e=F.parse(file,allow_unmaterialed=i>=4);positions=e['vertices_cm']*[1,-1,1];unique,ids=np.unique(positions,axis=0,return_inverse=True)
        uv=[];basis=[]
        if i<4:
            tree,_=sys.modules['_canopy_binary_fbx.parse_fbx'].parse(str(file));g=next(x for x in F.child(tree,'Objects').elems if x.id==b'Geometry')
            normal=e['corner_normals'].reshape(-1,3,3)*[1,-1,1]
            tangent=layer_values(g,'LayerElementTangent','Tangents',e['faces'],3).reshape(-1,3,3)*[1,-1,1]
            bitangent=layer_values(g,'LayerElementBinormal','Binormals',e['faces'],3).reshape(-1,3,3)*[-1,1,-1];basis=[normal,tangent,bitangent]
            for layer in (x for x in g.elems if x.id==b'LayerElementUV'):
                a=np.array(F.child(layer,'UV').props[0]).reshape(-1,2)
                if F.child(layer,'ReferenceInformationType').props[0]==b'IndexToDirect':a=a[np.array(F.child(layer,'UVIndex').props[0])]
                a=a.copy();a[:,1]=1-a[:,1];uv.append(a.reshape(-1,3,2))
        stages={}
        for stage in ['source','render']:
            f=folder/(('collision-' if i>=4 else '')+stage+'.json.gz');assert hashlib.sha256(f.read_bytes()).hexdigest()==receipt[stage+'_sha256']
            actual=np.array(json.loads(gzip.decompress(f.read_bytes()))['triangles']);expected=np.concatenate([positions[e['faces']]]+(basis if stage=='render' else [])+uv,axis=2)
            distances,indices=cKDTree(unique).query(actual[:,:,:3].reshape(-1,3));assert distances.max()<.02
            keys,want,cross=canonical(ids[e['faces']],np.zeros(len(expected)),expected);ak,have,ac=canonical(indices.reshape(-1,3),np.zeros(len(actual)),actual)
            assert np.array_equal(keys,ak) and len(np.unique(keys,axis=0))==len(keys),'Oriented unambiguous triangle correspondence'
            delta=np.abs(want-have);r=dict(triangles=len(actual),position_error_cm=float(delta[:,:,:3].max()),winding=bool((np.sum(cross*ac,axis=1)>0).all()))
            assert r['position_error_cm']<.02 and r['winding']
            if i<4:
                offset=12 if stage=='render' else 3;r['uv_error']=float(delta[:,:,offset:].max());assert r['uv_error']<2e-6
                if stage=='render':
                    nn,nt,nb=have[:,:,3:6],have[:,:,6:9],have[:,:,9:12];sn,st,sb=want[:,:,3:6],want[:,:,6:9],want[:,:,9:12]
                    defined=np.linalg.norm(st,axis=2)>1e-8;assert np.array_equal(defined,np.linalg.norm(sb,axis=2)>1e-8)
                    r['normal_error']=float(delta[:,:,3:6].max());r['defined_tangent_error']=float(delta[:,:,6:9][defined].max(initial=0));assert r['normal_error']<.004 and r['defined_tangent_error']<.004
                    sign=np.sign(np.sum(np.cross(sn,st)*sb,axis=2));r['bitangent_error']=float(np.abs((np.cross(nn,nt)*sign[:,:,None]-nb)[defined]).max(initial=0));assert r['bitangent_error']<1e-6
                    fallback=~defined
                    for v in [nn,nt,nb]:assert ((np.linalg.norm(v[fallback],axis=1)>.99)&(np.linalg.norm(v[fallback],axis=1)<1.01)).all()
                    for a,b in [(nn,nt),(nn,nb),(nt,nb)]:assert (np.abs(np.sum(a[fallback]*b[fallback],axis=1))<.02).all()
                    r['valid_fallback_corners']=int(fallback.sum())
            stages[stage]=r
        rows.append(dict(name=name,fbx_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),stages=stages))
    report=dict(result='BEACH_PROFILE_NATIVE_GEOMETRY_PASS',assets=rows,scope='All six source/render LOD payloads, oriented triangles, UVs and render normal/tangent basis. No scene visual or gameplay acceptance.')
    (source/'native-verification.json').write_text(json.dumps(report,indent=2)+'\n');p['native_geometry_verified']=True;profile.write_text(json.dumps(p,indent=2)+'\n');print(json.dumps(report,indent=2))

if __name__=='__main__':main()

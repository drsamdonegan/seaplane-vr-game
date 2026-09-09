"""Verify the final deck candidate's native surface, UVs, shading and colour transport."""
from pathlib import Path
import gzip,hashlib,json
import numpy as np
from scipy.spatial import cKDTree
from verify_pier_lightmap_exports import geometry,uv_layers
from verify_pier_lightmap_native import matched
from verify_shore_shading import layer_values
import canopy_fbx as F
ROOT=Path(__file__).resolve().parents[2];SOURCE=ROOT/'artifacts/environment/pier-distance-v1'

def main():
    rows=[];near={};manifest=json.loads((SOURCE/'manifest.json').read_text());parts={r['name']:r['part'] for r in manifest['assets']}
    for run in ['pier-distance-basis-read-a-1','pier-distance-basis-read-b-1']:
        folder=ROOT/'gates/mcp'/run;r=json.loads((folder/'result.json').read_text());assert r['result'].endswith('_PASS')
        for name,mesh in r['meshes'].items():
            for lod,item in enumerate(mesh['lods']):
                key=name+('_LOD1' if lod else '');f,g=geometry(SOURCE/('export-normal' if lod else 'export-native-basis')/(key+'.fbx'));pos=f['vertices_cm'][f['faces']]*[1,-1,1]
                uv=[np.stack((v[:,0],np.float32(1)-v[:,1]),axis=1).reshape(-1,3,2) for v in uv_layers(g)]
                normals=f['corner_normals'].reshape(-1,3,3)*[1,-1,1]
                tangent=layer_values(g,'LayerElementTangent','Tangents',f['faces'],3).reshape(-1,3,3)*[1,-1,1]
                # Unreal's imported V coordinate is 1-V, so its texture-V basis
                # has the opposite sign after the spatial Y-axis reflection.
                bitangent=-layer_values(g,'LayerElementBinormal','Binormals',f['faces'],3).reshape(-1,3,3)*[1,-1,1]
                expected={'source':np.concatenate([pos]+uv,axis=2),'render':np.concatenate([pos,normals,tangent,bitangent]+uv,axis=2)};checks={}
                for stage in ['source','render']:
                    file=folder/name/str(lod)/(stage+'.json.gz');assert hashlib.sha256(file.read_bytes()).hexdigest()==item[stage+'_sha256']
                    actual=np.array(json.loads(gzip.decompress(file.read_bytes()))['triangles']);want,have=matched(expected[stage],actual)
                    pe=float(np.abs(want[:,:,:3]-have[:,:,:3]).max());ue=float(np.abs(want[:,:,-6:]-have[:,:,-6:]).max());assert pe<.02 and ue<2e-6
                    checks[stage]=dict(position_error_cm=pe,uv_error=ue,triangles=len(actual),oriented_topology=True)
                    if stage=='render':
                        du=want[:,1,12:14]-want[:,0,12:14];dv=want[:,2,12:14]-want[:,0,12:14]
                        noncollapsed=np.abs(du[:,0]*dv[:,1]-du[:,1]*dv[:,0])>1e-12
                        defined=(np.linalg.norm(want[:,:,6:9],axis=2)>.5)&(np.linalg.norm(want[:,:,9:12],axis=2)>.5)&noncollapsed[:,None]
                        ne=float(np.abs(want[:,:,3:6]-have[:,:,3:6]).max());te=float(np.abs(want[:,:,6:9]-have[:,:,6:9])[defined].max(initial=0));be=float(np.abs(want[:,:,9:12]-have[:,:,9:12])[defined].max(initial=0))
                        assert ne<.008 and te<.008 and be<.008,(key,ne,te,be)
                        checks[stage].update(normal_error=ne,tangent_error=te,bitangent_error=be,undefined_source_basis_corners=int((~defined).sum()))
                        if lod==0:near.setdefault(parts[name],[]).append(actual[:,:,:16])
                c=F.child(g,'LayerElementColor');colors=np.array(F.child(c,'Colors').props[0]).reshape(-1,4)[np.array(F.child(c,'ColorIndex').props[0])];colors=np.clip(colors,0,1)
                file=folder/name/str(lod)/'colors.json.gz';assert hashlib.sha256(file.read_bytes()).hexdigest()==item['colors_sha256'];native=json.loads(gzip.decompress(file.read_bytes()))
                if not native['present']:
                    assert np.all(colors==1),'Absent color buffer only valid for default white'
                    checks['colors']=dict(default_white=True)
                else:
                    wanted=np.concatenate([pos.reshape(-1,3),colors],axis=1);actual=np.array(native['vertices']);scale=np.array([.02]*3+[1/255+.00001]*4)
                    _,ids=cKDTree(wanted/scale).query(actual/scale);delta=np.abs(actual-wanted[ids]);assert (delta[:,:3]<.02).all() and (delta[:,3:]<=1/255+.00001).all()
                    checks['colors']=dict(maximum_channel_error=float(delta[:,3:].max()),serialized_srgb_quantized=True)
                assert set(item['material_slots'])==set(f['material_indices'].tolist()),'Material roles inventory'
                rows.append(dict(name=key,lod=lod,checks=checks))
    preservation={}
    for part,pieces in near.items():
        baseline=ROOT/'gates/mcp/pier-lm-read-1'/part/'0/render.json.gz'
        old=np.array(json.loads(gzip.decompress(baseline.read_bytes()))['triangles']);want,have=matched(old,np.concatenate(pieces))
        pe=float(np.abs(want[:,:,:3]-have[:,:,:3]).max());ue=float(np.abs(want[:,:,12:]-have[:,:,12:]).max());ne=float(np.abs(want[:,:,3:6]-have[:,:,3:6]).max())
        valid=np.linalg.norm(want[:,:,6:9],axis=2)>.5
        be=float(np.abs(want[:,:,6:12]-have[:,:,6:12])[valid].max(initial=0))
        assert pe<.02 and ue<2e-6 and ne<.008 and be<.008,(part,pe,ue,ne,be)
        if (~valid).any():
            # The old bearers contain 16 zero-length texture tangents.
            # Unreal rebuilds these as a usable orthogonal fallback; zero
            # vectors have no shading direction to preserve.
            assert part=='SM_Pier_Neck' and (~valid).sum()==16
            assert np.all(want[:,:,6:9][~valid]==0)
            tangent=have[:,:,6:9][~valid];normal=have[:,:,3:6][~valid]
            assert np.max(np.abs(np.linalg.norm(tangent,axis=1)-1))<.01 and np.max(np.abs((normal*tangent).sum(axis=1)))<.01
        preservation[part]=dict(triangles=len(old),position_error_cm=pe,uv_error=ue,normal_error=ne,defined_basis_error=be,zero_length_bearer_tangents_replaced_by_engine_fallback=int((~valid).sum()))
    result=dict(status='PASS',lods=rows,near_native_preservation=preservation,scope='Every source/render triangle position, winding, all three UV channels, defined normal/tangent/bitangent transport and exported color values. All near geometry, including undefined source tangent fallbacks, compared with preserved native deck. Absent native color overlay allowed only for entirely white serialized values. Physics unchanged by design, not a playable journey or stereo proof.')
    out=ROOT/'gates/pier-lod-review/native-verification.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(status='PASS',lods=len(rows))))

if __name__=='__main__':main()

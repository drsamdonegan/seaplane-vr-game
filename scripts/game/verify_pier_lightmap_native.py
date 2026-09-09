"""Native all-LOD render preservation and real imported lightmap layout checks."""
from pathlib import Path
import contextlib,gzip,hashlib,io,json
import numpy as np
from scipy.spatial import cKDTree
from verify_pine_material_native import canonical
from verify_cliff_lightmap_uv import check
import verify_lightmap_padding as padding
from verify_pier_lightmap_exports import geometry,uv_layers,SOURCE

ROOT=Path(__file__).resolve().parents[2]


def load(folder,receipt,stage):
    file=folder/(stage+'.json.gz')
    assert hashlib.sha256(file.read_bytes()).hexdigest()==receipt[stage+'_sha256']
    return np.array(json.loads(gzip.decompress(file.read_bytes()))['triangles'])


def matched(before,after):
    unique,ids=np.unique(before[:,:,:3].reshape(-1,3),axis=0,return_inverse=True)
    distances,indices=cKDTree(unique).query(after[:,:,:3].reshape(-1,3))
    assert distances.max()<.02
    bk,bv,bc=canonical(ids.reshape(-1,3),np.zeros(len(before)),before)
    ak,av,ac=canonical(indices.reshape(-1,3),np.zeros(len(after)),after)
    assert np.array_equal(bk,ak) and len(np.unique(bk,axis=0))==len(bk)
    assert (np.sum(bc*ac,axis=1)>0).all()
    return bv,av


def main():
    out=ROOT/'gates/pier-lightmap-native';out.mkdir(exist_ok=True)
    target=out/'integration.json';assert not target.exists(),'Retain earlier report'
    baseline=ROOT/'gates/mcp/pier-lm-inspect-1';candidate=ROOT/'gates/mcp/pier-lm-read-1'
    br=json.loads((baseline/'result.json').read_text());cr=json.loads((candidate/'result.json').read_text())
    assert cr['result']=='PIER_LIGHTMAP_READ_PASS'
    source=json.loads((SOURCE/'fbx-verification.json').read_text());assert source['status']=='PASS'
    rows=[]
    for row in source['lods']:
        name,base,lod=row['name'],row['base'],row['lod']
        current=cr['meshes'][base]['lods'][lod];prior=br['meshes'][base]['lods'][lod]
        e,g=geometry(SOURCE/'export-channel'/(name+'.fbx'))
        tex=uv_layers(g);tex=[np.stack((v[:,0],1-v[:,1]),axis=1).reshape(-1,3,2) for v in tex]
        fbx=np.concatenate([e['vertices_cm'][e['faces']]*[1,-1,1]]+tex,axis=2)
        stages={}
        for stage in ['source','render']:
            before=load(baseline/base/str(lod),prior,stage)
            actual=load(candidate/base/str(lod),current,stage)
            bv,av=matched(before,actual)
            delta=np.abs(bv-av[:,:,:before.shape[2]])
            preserved=bool(np.array_equal(bv,av[:,:,:before.shape[2]]))
            uv_offset=5 if stage=='source' else 14
            uv=actual[:,:,uv_offset:uv_offset+2];resolution=row['effective_resolution']
            layout=check(uv,actual[:,:,:3]*.01)
            vertices,ids=np.unique(actual[:,:,:3].reshape(-1,3),axis=0,return_inverse=True)
            array=out/(name+'-'+stage+'.npz')
            np.savez_compressed(array,loops=ids.reshape(-1,1),uv2=uv.reshape(-1,2))
            with contextlib.redirect_stdout(io.StringIO()):padding.main(array,out/(name+'-'+stage+'-padding.json'),resolution)
            pad=json.loads((out/(name+'-'+stage+'-padding.json')).read_text())
            border=float(np.minimum(uv,1-uv).min()*resolution)
            density=layout['minimum_area_density_at_4096']*resolution/4096
            valid=layout['overlapping_pairs']==layout['collapsed_uv_faces']==0 and layout['within_unit_square'] and pad['status']=='PASS' and border>=4-1e-4 and density>=4
            stages[stage]=dict(preserved_exact=preserved,maximum_old_component_difference=float(delta.max()),
                new_layout_valid=valid,minimum_area_density=density,border_pixels=border,
                overlapping_pairs=layout['overlapping_pairs'],collapsed_faces=layout['collapsed_uv_faces'])
            if stage=='source':
                want,have=matched(fbx,actual);error=float(np.abs(want-have).max())
                stages[stage]['fbx_position_uv_error']=error
                stages[stage]['new_layout_valid'] &= error<2e-5
        passed=all(v['preserved_exact'] and v['new_layout_valid'] for v in stages.values())
        result=dict(name=name,base=base,lod=lod,status='PASS' if passed else 'FAIL',stages=stages,
                    source_sha256=current['source_sha256'],render_sha256=current['render_sha256'],fbx_sha256=row['fbx_sha256'])
        (out/(name+'.json')).write_text(json.dumps(result,indent=2)+'\n');rows.append(result)
    report=dict(status='PASS' if all(r['status']=='PASS' for r in rows) else 'FAIL',lods=rows,
                scope='All original source and rendered positions/UV0/normals/tangents/bitangents remain exact. New UV1 source/render overlap, collapse, range, border, padding and minimum area density checked. No bake or VR acceptance.')
    target.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({r['name']:{'status':r['status'],'stages':r['stages']} for r in rows}))
    assert report['status']=='PASS'


if __name__=='__main__':main()

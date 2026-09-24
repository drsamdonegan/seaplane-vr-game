"""Independent original-field and new-channel FBX verification."""
from pathlib import Path
import hashlib,json,numpy as np
from verify_lighting_sector_exports import geometry,values

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/cliff01-lighting-v1'


def verify(OUT=OUT,original=None,expected_count=7,expect_no_colors=False):
    base,g=geometry(original or ROOT/'artifacts/environment/lagoon-reshape-v1/SM_NAV_InteriorCliff_01.fbx')
    fields=[('LayerElementNormal','Normals','NormalsIndex',3),('LayerElementTangent','Tangents','',3),('LayerElementBinormal','Binormals','',3),('LayerElementColor','Colors','ColorIndex',4)]
    if expect_no_colors:
        assert not any(x.id==b'LayerElementColor' for x in g.elems), 'Expected an original without vertex colours'
        fields=[field for field in fields if field[0]!='LayerElementColor']
    originals={k:values(g,k,f,i,w) for k,f,i,w in fields};seen=[];rows=[]
    for file in sorted((OUT/'export').glob('*.fbx')):
        d=dict(np.load(OUT/(file.stem+'.npz')));ids=d['original_faces'];corners=(ids[:,None]*3+np.arange(3)).ravel();seen.extend(ids.tolist());e,new=geometry(file)
        checks=dict(name=e['model']==file.stem,faces=np.array_equal(e['faces'],d['loops'].reshape(-1,3)),surface=np.array_equal(e['vertices_cm'][e['faces']],base['vertices_cm'][base['faces'][ids]]),materials=np.array_equal(e['material_indices'],base['material_indices'][ids]),slots=e['material_slots']==base['material_slots'],units=e['unit_scale']==base['unit_scale'],axes=e['axes']==base['axes'],uv_count=e['uv_count']==4)
        if expect_no_colors:checks['original_color_absence']=not any(x.id==b'LayerElementColor' for x in new.elems)
        for k,f,i,w in fields:checks[k]=np.array_equal(values(new,k,f,i,w),originals[k][corners])
        for channel in range(4):
            actual=values(new,'LayerElementUV','UV','UVIndex',2,channel);checks['uv'+str(channel)]=np.array_equal(actual,d['uv'+str(channel)])
            if channel<2:checks['original_uv'+str(channel)]=np.array_equal(actual,values(g,'LayerElementUV','UV','UVIndex',2,channel)[corners])
        assert all(checks.values()),(file.stem,checks)
        rows.append(dict(name=file.stem,triangles=len(ids),checks=checks,sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
    assert len(rows)==expected_count and sorted(seen)==list(range(len(base['faces'])))
    result=dict(status='PASS',all_original_triangles_once=True,sectors=rows,native_verified=False)
    (OUT/'fbx-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(f'{len(rows)} FBX files preserve all original fields and four UV channels')
    return result


if __name__=='__main__':verify()

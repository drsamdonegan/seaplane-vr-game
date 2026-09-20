from pathlib import Path
import json,numpy as np,hashlib
H=Path(__file__).parent;R=H.parents[3];T=H.with_name('twig-continuity-v001');rows=[]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for v in json.loads((T/'variants.json').read_text())['variants']:
    folder=T/v['name'];manifest=json.loads((folder/'export-1/manifest.json').read_text());a,b=[R/manifest['rows'][i]['arrays'] for i in (2,3)]
    aa,bb=np.load(a),np.load(b);assert aa.files==bb.files
    equal={k:np.array_equal(aa[k],bb[k]) for k in aa.files};assert all(equal.values()),(v['name'],equal)
    native=json.loads((folder/'native-import.json').read_text())['rows'];pairs=[]
    for x,y in zip(native[2]['sections'],native[3]['sections']):
        assert {k:x[k] for k in x if k!='files'}=={k:y[k] for k in y if k!='files'}
        fields={k:x['files'][k]['sha256']==y['files'][k]['sha256'] for k in x['files']};assert all(fields.values()),(v['name'],fields);pairs.append(fields)
    rows.append(dict(name=v['new_name'],arrays_equal=equal,source_lod2_sha256=sha(a),source_lod3_sha256=sha(b),native_sections_byte_equal=pairs))
(H/'duplicate-lods.json').write_text(json.dumps(dict(result='ALL18_FAR_LODS_SOURCE_AND_NATIVE_IDENTICAL',rows=rows),indent=2)+'\n')
print('18 mature trees: source arrays and recorded native render buffers identical for LOD2/3')

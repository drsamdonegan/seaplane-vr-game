"""CPU serializer dispatched by Unreal MCP; recover exact packed render bases.

FBX normalizes the exported packed vectors. Choose unit input vectors inside
their original quantization cells so the ordinary importer/build reproduces
the original signed-byte basis. Geometry and authored lighting UVs stay fixed.
"""
from pathlib import Path
import argparse,gzip,hashlib,importlib,json,sys
import numpy as np
import canopy_fbx as F
from verify_scanned_lighting_exports import equal_element
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/scanned-lighting-v1'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def unit_encoding(v):
    k=np.rint(v*127);assert np.max(np.abs(v*127-k))<1e-4
    lo=np.maximum(0,np.abs(k)-.499)/127;hi=np.minimum(1,(np.abs(k)+.499)/127)
    assert np.all(np.linalg.norm(lo,axis=1)<=1) and np.all(np.linalg.norm(hi,axis=1)>=1)
    left=np.zeros(len(v));right=np.ones(len(v))
    for _ in range(45):
        mid=(left+right)/2;z=lo+(hi-lo)*mid[:,None];small=(z*z).sum(axis=1)<1
        left=np.where(small,mid,left);right=np.where(small,right,mid)
    z=((lo+(hi-lo)*((left+right)/2)[:,None])*np.where(k<0,-1.,1.)).astype('f4')
    for _ in range(4):
        z=z/np.linalg.norm(z,axis=1)[:,None]
        assert np.array_equal(np.rint(z*127),k),'Packed basis must survive float normalization'
    return z

def canonical(t):
    k=min(range(3),key=lambda j:tuple(t[j,:3]));return tuple(np.roll(t[:,:3],-k,axis=0).ravel()),k

def main(index):
    manifest=json.loads((SOURCE/'manifest.json').read_text());row=manifest['rows'][index]
    folder=SOURCE/row['name'];input_file=folder/'export'/(row['name']+'.fbx')
    receipt=json.loads((folder/'fbx-verification.json').read_text());assert receipt['status']=='PASS' and sha(input_file)==receipt['fbx_sha256']
    read=ROOT/f'gates/mcp/scan-lm-direct-original-{index}'
    rr=json.loads((read/'result.json').read_text());assert rr['result']==f'SCAN_LIGHTING_READ_ORIGINAL_{index}_PASS' and sha(read/'render.json.gz')==rr['readback']['render_sha256']
    raw=np.array(json.load(gzip.open(read/'render.json.gz','rt'))['triangles']);lookup={}
    for t in raw:
        key,k=canonical(t);assert key not in lookup;lookup[key]=np.roll(t,-k,axis=0)
    facts=F.parse(input_file);parser=sys.modules['_canopy_binary_fbx.parse_fbx'];encoder=importlib.import_module('_canopy_binary_fbx.encode_bin')
    tree,version=parser.parse(str(input_file));old=next(e for e in F.child(tree,'Objects').elems if e.id==b'Geometry')
    positions=facts['vertices_cm'][facts['faces']]*[1,-1,1];ordered=[]
    for t in positions:
        key,k=canonical(t);ordered.append(np.roll(lookup.pop(key),k,axis=0))
    assert not lookup;ordered=np.array(ordered);assert np.array_equal(ordered[:,:,:3],positions)
    vectors={b'LayerElementNormal':(b'Normals',unit_encoding(ordered[:,:,3:6].reshape(-1,3))*[1,-1,1]),b'LayerElementTangent':(b'Tangents',unit_encoding(ordered[:,:,6:9].reshape(-1,3))*[1,-1,1])}
    def clone(node):
        out=encoder.FBXElem(node.id);methods={'B':'bool','C':'char','Z':'int8','Y':'int16','I':'int32','L':'int64','F':'float32','D':'float64','R':'bytes','S':'string','i':'int32_array','l':'int64_array','f':'float32_array','d':'float64_array','b':'bool_array','c':'byte_array'}
        for kind,value in zip(node.props_type,node.props):getattr(out,'add_'+methods[chr(kind)])(value)
        out.elems=[clone(e) for e in node.elems];return out
    encoded=clone(tree);g=next(e for e in F.child(encoded,'Objects').elems if e.id==b'Geometry')
    for layer_id,(field,values) in vectors.items():
        layer=next(e for e in g.elems if e.id==layer_id);raw_layer=next(e for e in old.elems if e.id==layer_id);assert F.child(raw_layer,'MappingInformationType').props[0]==b'ByPolygonVertex' and F.child(raw_layer,'ReferenceInformationType').props[0]==b'Direct'
        existing=next(e for e in layer.elems if e.id==field);replacement=encoder.FBXElem(field);replacement.add_float64_array(values.ravel());layer.elems[layer.elems.index(existing)]=replacement
    out=folder/'export-native-basis';out.mkdir(exist_ok=False);file=out/(row['name']+'.fbx');encoder.write(str(file),encoded,version)
    reread,_=parser.parse(str(file));new=next(e for e in F.child(reread,'Objects').elems if e.id==b'Geometry')
    for a,b in zip(old.elems,new.elems):
        if a.id not in vectors:equal_element(a,b)
        else:
            field,values=vectors[a.id];assert np.array_equal(np.array(next(e for e in b.elems if e.id==field).props[0]).reshape(-1,3),values)
            for x,y in zip(a.elems,b.elems):
                if x.id!=field:equal_element(x,y)
    data=np.load(folder/'lighting-repaired.npz');uvs=[ordered[:,:,12:14]]
    for channel in [1,2]:
        uv=data['uv'+str(channel)].astype('f8').reshape(-1,3,2).copy();uv[:,:,1]=1-uv[:,:,1];uvs.append(uv.astype('f4'))
    target=np.concatenate([positions,*uvs],axis=2)
    with gzip.open(out/'native-uv-target.json.gz','wt',encoding='utf8') as handle:json.dump({'triangles':target.tolist()},handle,separators=(',',':'))
    result=dict(status='ENCODING_VERIFIED_NATIVE_READBACK_REQUIRED',name=row['name'],index=index,source_fbx_sha256=sha(input_file),original_render_sha256=sha(read/'render.json.gz'),fbx_sha256=sha(file),uv_target_sha256=sha(out/'native-uv-target.json.gz'),geometry_uv_layers_unchanged=True,packed_normal_tangent_encoding_exact=True)
    (out/'receipt.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--index',type=int,choices=range(12),required=True);main(p.parse_args().index)

"""Unreal-MCP-dispatched transport of the preserved native close-deck packed basis."""
from pathlib import Path
import gzip,hashlib,importlib,json,sys
import numpy as np
import canopy_fbx as F
from encode_scanned_native_basis import unit_encoding,canonical
from verify_scanned_lighting_exports import equal_element
ROOT=Path(__file__).resolve().parents[2];SOURCE=ROOT/'artifacts/environment/pier-distance-v1'

def main():
    manifest=json.loads((SOURCE/'manifest.json').read_text());out=SOURCE/'export-native-basis';assert not (out/'receipt.json').exists();out.mkdir(exist_ok=True);rows=[]
    assert {p.name for p in out.iterdir()}<={r['name']+'.fbx' for r in manifest['assets']}
    def encode(v):
        zero=np.all(v==0,axis=1);result=np.zeros_like(v);result[~zero]=unit_encoding(v[~zero]);return result
    lookup={}
    for part in {r['part'] for r in manifest['assets']}:
        raw=np.array(json.loads(gzip.decompress((ROOT/'gates/mcp/pier-lm-read-1'/part/'0/render.json.gz').read_bytes()))['triangles']);lookup[part]={}
        for t in raw:
            key,k=canonical(t);assert key not in lookup[part];lookup[part][key]=np.roll(t,-k,axis=0)
    for row in manifest['assets']:
        name=row['name'];file=SOURCE/'export-normal'/(name+'.fbx');facts=F.parse(file);parser=sys.modules['_canopy_binary_fbx.parse_fbx'];encoder=importlib.import_module('_canopy_binary_fbx.encode_bin')
        tree,version=parser.parse(str(file));old=next(e for e in F.child(tree,'Objects').elems if e.id==b'Geometry');pos=facts['vertices_cm'][facts['faces']]*[1,-1,1];ordered=[]
        for t in pos:
            key,k=canonical(t);ordered.append(np.roll(lookup[row['part']].pop(key),k,axis=0))
        ordered=np.array(ordered);assert np.array_equal(ordered[:,:,:3],pos)
        vectors={b'LayerElementNormal':(b'Normals',encode(ordered[:,:,3:6].reshape(-1,3))*[1,-1,1]),b'LayerElementTangent':(b'Tangents',encode(ordered[:,:,6:9].reshape(-1,3))*[1,-1,1]),b'LayerElementBinormal':(b'Binormals',-ordered[:,:,9:12].reshape(-1,3)*[1,-1,1])}
        def clone(node):
            value=encoder.FBXElem(node.id);methods={'B':'bool','C':'char','Z':'int8','Y':'int16','I':'int32','L':'int64','F':'float32','D':'float64','R':'bytes','S':'string','i':'int32_array','l':'int64_array','f':'float32_array','d':'float64_array','b':'bool_array','c':'byte_array'}
            for kind,item in zip(node.props_type,node.props):getattr(value,'add_'+methods[chr(kind)])(item)
            value.elems=[clone(e) for e in node.elems];return value
        encoded=clone(tree);g=next(e for e in F.child(encoded,'Objects').elems if e.id==b'Geometry')
        for layer_id,(field,values) in vectors.items():
            layer=next(e for e in g.elems if e.id==layer_id)
            # Normal export may be indexed; use explicit per-corner transport.
            ref=next(e for e in layer.elems if e.id==b'ReferenceInformationType');replacement=encoder.FBXElem(ref.id);replacement.add_string(b'Direct');layer.elems[layer.elems.index(ref)]=replacement
            layer.elems=[e for e in layer.elems if e.id not in [field,field+b'Index']]
            replacement=encoder.FBXElem(field);replacement.add_float64_array(values.ravel());layer.elems.append(replacement)
        target=out/(name+'.fbx')
        if not target.exists():encoder.write(str(target),encoded,version)
        reread,_=parser.parse(str(target));new=next(e for e in F.child(reread,'Objects').elems if e.id==b'Geometry')
        for a,b in zip(old.elems,new.elems):
            if a.id not in vectors or a.props[0]!=0:equal_element(a,b)
            else:
                field,values=vectors[a.id]
                actual=np.array(next(e for e in b.elems if e.id==field).props[0]).reshape(-1,3)
                assert np.array_equal(actual,values),(name,field,float(np.abs(actual-values).max()))
        rows.append(dict(name=name,sha256=hashlib.sha256(target.read_bytes()).hexdigest(),geometry_uv_colors_unchanged=True))
    assert all(not v for v in lookup.values())
    result=dict(status='ENCODED_REQUIRES_NATIVE_VERIFICATION',assets=rows,near_triangles=7992)
    (out/'receipt.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(status=result['status'],assets=len(rows))))

if __name__=='__main__':main()

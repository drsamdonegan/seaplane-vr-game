"""Independent FBX check: retain every native geometry/basis/material-UV field."""
from pathlib import Path
import argparse,hashlib,json,sys
import numpy as np
import canopy_fbx as F
from verify_lighting_sector_exports import values
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/scanned-lighting-v1'
def equal_element(a,b):
    assert a.id==b.id and a.props_type==b.props_type and len(a.props)==len(b.props) and len(a.elems)==len(b.elems),a.id
    for x,y in zip(a.props,b.props):
        if isinstance(x,(str,bytes,bool,int,float)):assert x==y,a.id
        else:assert np.array_equal(np.asarray(x),np.asarray(y)),a.id
    for x,y in zip(a.elems,b.elems):equal_element(x,y)
def main(index=None):
    manifest=json.loads((SOURCE/'manifest.json').read_text());results=[]
    for i,row in enumerate(manifest['rows']):
        if index is not None and i!=index:continue
        folder=SOURCE/row['name'];file=folder/'export'/(row['name']+'.fbx');data=dict(np.load(folder/'lighting-repaired.npz'));facts=F.parse(file);parser=sys.modules['_canopy_binary_fbx.parse_fbx'];tree,_=parser.parse(str(ROOT/row['source']));candidate,_=parser.parse(str(file));old=[e for e in F.child(tree,'Objects').elems if e.id==b'Geometry'][row['lod']];new=next(e for e in F.child(candidate,'Objects').elems if e.id==b'Geometry')
        assert facts['model']==row['name'] and facts['uv_count']==3 and facts['unit_scale']==1 and len(facts['faces'])==row['triangles']
        assert len(new.elems)==len(old.elems)+4
        for a,b in zip(old.elems,new.elems[:len(old.elems)]):equal_element(a,b)
        assert np.array_equal(facts['vertices_cm'],data['vertices']) and np.array_equal(facts['faces'],data['loops'].reshape(-1,3))
        # Native FBX V conversion can produce doubles not representable in
        # Blender's float32 UV storage. The complete original UV0 FBX element
        # already passed exact comparison above; this check covers its source
        # representation only. New lighting/guard channels remain exact.
        assert np.array_equal(values(new,'LayerElementUV','UV','UVIndex',2,0).astype(np.float32),data['uv0'])
        for channel in [1,2]:assert np.array_equal(values(new,'LayerElementUV','UV','UVIndex',2,channel),data['uv'+str(channel)]),(row['name'],channel)
        assert F.properties(F.child(candidate,'GlobalSettings'))==F.properties(F.child(tree,'GlobalSettings'))
        oldmodel=next(e for e in F.child(tree,'Objects').elems if e.id==b'Model' and F.name(e)==row['original']+'_LOD'+str(row['lod']));newmodel=next(e for e in F.child(candidate,'Objects').elems if e.id==b'Model');assert F.properties(oldmodel)==F.properties(newmodel)
        r=dict(status='PASS',name=row['name'],lod=row['lod'],triangles=row['triangles'],native_original_geometry_basis_uv0_all_fields_exact=True,source_geometry_exact=True,authored_uv1_uv2_exact=True,fbx_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),lighting_sha256=hashlib.sha256((folder/'lighting-repaired.npz').read_bytes()).hexdigest());(folder/'fbx-verification.json').write_text(json.dumps(r,indent=2)+'\n');results.append(r);print(row['name'],'PASS',flush=True)
    if index is None:
        assert len(results)==12;(SOURCE/'fbx-verification.json').write_text(json.dumps(dict(status='PASS',lods=results,native_candidate_verified=False),indent=2)+'\n')
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--index',type=int,choices=range(12));args=parser.parse_args();main(args.index)

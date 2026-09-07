"""FBX-based positive and corruption controls for the pending native readback verifier.

These inputs simulate the documented Unreal axis/UV conversion. They are not native
readbacks and cannot pass native import, material, visual or headset acceptance.
"""
from pathlib import Path
import json
import sys
import numpy as np
import canopy_fbx as F
import verify_pine_material_native as V

ROOT = Path(__file__).resolve().parents[2]


def fbx_controls(file):
    parsed = F.parse(file)
    raw,_ = sys.modules['_canopy_binary_fbx.parse_fbx'].parse(str(file))
    geometry = next(obj for obj in F.child(raw,'Objects').elems if obj.id==b'Geometry')
    layers = [item for item in geometry.elems if item.id==b'LayerElementUV']
    uvs = []
    for layer in layers:
        values = np.asarray(F.child(layer,'UV').props[0]).reshape(-1,2)
        indices = np.asarray(F.child(layer,'UVIndex').props[0])
        uv = values[indices].astype(np.float32).reshape(-1,3,2)
        uv[:,:,1] = np.float32(1)-uv[:,:,1]
        uvs.append(uv)
    positions = parsed['vertices_cm'][parsed['faces']]*[1,-1,1]
    normals = parsed['corner_normals'].reshape(-1,3,3)*[1,-1,1]
    return (np.concatenate([positions,*uvs],axis=2),
            np.concatenate([positions,normals,uvs[0]],axis=2),parsed['material_indices'])


def reject(label, data, actual, roles, stage, edit):
    changed, changed_roles = actual.copy(), roles.copy()
    changed, changed_roles = edit(changed,changed_roles)
    try:
        V.compare(data,changed,changed_roles,stage)
    except ValueError as error:
        return {'case':label,'rejected':True,'reason':str(error)}
    raise AssertionError('Verifier accepted corrupted data: '+label)


def main():
    source = ROOT/'artifacts/environment/pine-material-source-v1'
    manifest = json.loads((source/'manifest.json').read_text())
    out = ROOT/'gates/pine-material-native/verifier-controls.json'
    assert not out.exists(), 'Preserve previous verifier controls'
    positive, negative = [], []
    for row in manifest['lods']:
        data = np.load(source/(row['name']+'.npz'))
        stored,rendered,roles = fbx_controls(source/(row['name']+'.fbx'))
        # Reorder whole triangles and cyclically rotate their corners. Import order
        # may differ, so correct correspondence must survive those changes.
        order = np.arange(len(stored)-1,-1,-1)
        positive.append({'lod':row['lod'],
                         'source':V.compare(data,stored[order][:,[1,2,0]],roles[order],'source'),
                         'render':V.compare(data,rendered[order][:,[2,0,1]],roles[order],'render')})
        if row['lod']!=0:
            continue
        def lost_blend(a,r): a[:,:,5]=0; return a,r
        def altered_uv(a,r): a[0,0,3]+=.1; return a,r
        def wrong_role(a,r): r[0]=(r[0]+1)%4; return a,r
        def duplicate(a,r): a[1]=a[0]; r[1]=r[0]; return a,r
        def reversed_winding(a,r): a[0]=a[0,[2,1,0]]; return a,r
        def moved_vertex(a,r): a[0,0,2]+=1; return a,r
        def inverted_normal(a,r): a[0,0,3:6]*=-1; return a,r
        for label,edit in [('lost trunk blend',lost_blend),('changed UV0',altered_uv),
                           ('wrong material role',wrong_role),('duplicate/missing triangle',duplicate),
                           ('reversed winding',reversed_winding),('moved vertex',moved_vertex),
                           ('missing triangle',lambda a,r:(a[:-1],r[:-1]))]:
            negative.append(reject(label,data,stored,roles,'source',edit))
        negative.append(reject('inverted render normal',data,rendered,roles,'render',inverted_normal))
    result = {'result':'PINE_VERIFIER_FBX_CONTROLS_PASS','native_readback_tested':False,
              'scope':'Serialized FBX converted to simulated Unreal coordinates; verifier sensitivity only',
              'positive':positive,'negative':negative}
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({'result':result['result'],'positive_lods':len(positive),'corruptions_rejected':len(negative),'native_readback_tested':False}))


if __name__=='__main__':
    main()

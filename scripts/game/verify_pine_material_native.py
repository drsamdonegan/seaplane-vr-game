"""Compare public Unreal pine readback with prepared source geometry and material UVs.

Uses host NumPy/SciPy only. Coverage is MeshDescription UV0/UV1 and render normal/UV0;
render UV1, tangents, material appearance and stereo behaviour are explicitly unverified.
"""
from pathlib import Path
import argparse
import gzip
import hashlib
import json
import numpy as np
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[2]
SOURCE_ROLES = ['pine_tree_01_bark','pine_tree_01_trunk_b','pine_tree_01_twig','pine_tree_01_dead_branches']
# Same FBX/Unreal correspondence limits used by verify_navigation_import.py.
POSITION_CM, UV_ERROR, RENDER_NORMAL_ERROR = .02, 2e-6, .02


def require(value, message):
    if not value:
        raise ValueError(message)


def canonical(ids, roles, values):
    corner_order = np.argsort(ids,axis=1)
    keys = np.column_stack([roles,np.take_along_axis(ids,corner_order,1)])
    row_order = np.lexsort(keys.T[::-1])
    cross = np.cross(values[:,1,:3]-values[:,0,:3],values[:,2,:3]-values[:,0,:3])
    return (keys[row_order],np.take_along_axis(values,corner_order[:,:,None],1)[row_order],cross[row_order])


def compare(data, actual, roles, stage):
    require(stage in ['source','render'], 'Unknown correspondence stage')
    require(actual.shape==(len(data['faces']),3,7 if stage=='source' else 8), 'Readback shape/triangle count differs')
    require(np.isfinite(actual).all(), 'Nonfinite native data')
    points = (data['xyz']*np.float32(100)).astype(float)*[1,-1,1]
    unique, source_ids = np.unique(points,axis=0,return_inverse=True)
    distances, ids = cKDTree(unique).query(actual[:,:,:3].reshape(-1,3),workers=1)
    require(distances.max()<=POSITION_CM, 'Native positions differ from source axes/units')
    faces, loops = data['faces'], data['loops'].reshape(-1,3)
    uv0 = data['uv0'][loops].copy()
    uv0[:,:,1] = np.float32(1)-uv0[:,:,1]
    if stage=='source':
        uv1 = data['uv1'][loops].copy()
        uv1[:,:,1] = np.float32(1)-uv1[:,:,1]
        expected = np.concatenate([points[faces],uv0,uv1],axis=2)
    else:
        normals = data['normals'][loops].astype(float)*[1,-1,1]
        expected = np.concatenate([points[faces],normals,uv0],axis=2)
    source_keys, wanted, wanted_cross = canonical(source_ids[faces],data['roles'],expected)
    keys, observed, observed_cross = canonical(ids.reshape(-1,3),roles,actual)
    require(len(np.unique(source_keys,axis=0))==len(source_keys), 'Source duplicate topology needs separate review')
    require(np.array_equal(keys,source_keys), 'Native topology, triangle multiplicity or material roles differ')
    require(np.all(np.sum(wanted_cross*observed_cross,axis=1)>0), 'Native triangle winding is reversed or degenerate')
    position_error = float(np.max(np.abs(observed[:,:,:3]-wanted[:,:,:3])))
    require(position_error<=POSITION_CM, 'Native corner position differs')
    uv_start = 3 if stage=='source' else 6
    uv_error = float(np.max(np.abs(observed[:,:,uv_start:]-wanted[:,:,uv_start:])))
    require(uv_error<=UV_ERROR, 'Native material UV correspondence differs')
    result = {'triangles':len(faces),'topology_roles_winding_pass':True,
              'position_error_cm_max':position_error,'uv_error_max':uv_error}
    if stage=='render':
        normal_error = float(np.max(np.abs(observed[:,:,3:6]-wanted[:,:,3:6])))
        require(normal_error<=RENDER_NORMAL_ERROR, 'Native render normals differ')
        result['normal_component_error_max'] = normal_error
    return result


def verify_file(path, source, manifest):
    require(path.resolve().is_relative_to(ROOT/'gates/mcp'), 'Actual MCP readback path required')
    receipt = json.loads((path.parent/'result.json').read_text(encoding='utf-8'))
    require(receipt['readback']['sha256']==hashlib.sha256(path.read_bytes()).hexdigest(), 'Native receipt/readback hash differs')
    require(receipt['source_manifest_sha256']==hashlib.sha256((source/'manifest.json').read_bytes()).hexdigest(), 'Native receipt/source manifest differs')
    payload = json.loads(gzip.decompress(path.read_bytes()))
    require(payload['schema']=='pine-material-public-readback-v1', 'Unknown readback format')
    lod = payload['lod']
    require(isinstance(lod,int) and lod in range(4), 'Invalid readback LOD')
    require(receipt['result']=='PINE_NATIVE_READBACK'+str(lod)+'_PASS', 'Passing native LOD receipt required')
    asset = manifest['profile']['asset_name']
    destination = manifest['profile']['destination']
    require(payload['mesh']==destination+'/'+asset+'.'+asset, 'Readback is for a different mesh')
    package = ROOT/'unreal/SeaplaneVR/Content'/destination.removeprefix('/Game/')/(asset+'.uasset')
    require(payload['mesh_package_sha256']==hashlib.sha256(package.read_bytes()).hexdigest(), 'Saved native mesh changed since readback')
    slots = payload['slots']
    require(len(slots)==4 and set(slots)==set(SOURCE_ROLES), 'Native source material names differ')
    slot_roles = np.asarray([SOURCE_ROLES.index(name) for name in slots])
    data = np.load(source/(manifest['lods'][lod]['name']+'.npz'))
    groups = np.asarray(payload['source_groups'],dtype=int)
    require(groups.shape==(manifest['lods'][lod]['triangles'],) and np.isin(groups,range(4)).all(), 'Invalid native polygon groups')
    stored = compare(data,np.asarray(payload['source_triangles'],dtype=float),slot_roles[groups],'source')
    sections, roles = [], []
    for section in payload['render_sections']:
        slot = section['slot']
        require(slot in range(4), 'Invalid render section slot')
        vertices = np.asarray(section['vertices'],dtype=float)
        indices = np.asarray(section['indices'],dtype=int)
        require(vertices.ndim==2 and vertices.shape[1]==8 and len(indices)%3==0
                and indices.min()>=0 and indices.max()<len(vertices), 'Malformed render section')
        triangles = vertices[indices].reshape(-1,3,8)
        sections.append(triangles)
        roles.extend([slot_roles[slot]]*len(triangles))
    rendered = compare(data,np.concatenate(sections),np.asarray(roles),'render')
    return {'lod':lod,'file':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'MeshDescription_position_uv0_uv1':stored,'render_position_normal_uv0':rendered}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--readback',type=Path,nargs='+',required=True)
    parser.add_argument('--out',type=Path,required=True)
    args = parser.parse_args()
    require(not args.out.exists() and args.out.resolve().is_relative_to(ROOT/'gates'), 'Fresh repository evidence output required')
    profile = json.loads((ROOT/'scripts/game/pine_material_parity.json').read_text(encoding='utf-8'))
    source = ROOT/profile['source_directory']
    manifest = json.loads((source/'manifest.json').read_text(encoding='utf-8'))
    require(all(hashlib.sha256((source/name).read_bytes()).hexdigest()==value for name,value in manifest['files'].items()), 'Source bundle changed')
    rows = [verify_file(path,source,manifest) for path in args.readback]
    require(sorted(row['lod'] for row in rows)==[0,1,2,3], 'Exactly four distinct native LOD readbacks required')
    result = {'result':'PINE_PUBLIC_NATIVE_CORRESPONDENCE_PASS','lods':rows,
              'render_uv1_verified':False,'tangents_verified':False,'material_appearance_accepted':False,
              'AAA_accepted':False,'scope':'Imported MeshDescription position/UV0/UV1 and rendered position/normal/UV0 only'}
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({'result':result['result'],'lods':len(rows),'receipt':str(args.out)}))


if __name__=='__main__':
    main()

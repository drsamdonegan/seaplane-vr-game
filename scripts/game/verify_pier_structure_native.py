"""Compare the three native LODs with serialized source, including vertex colour encoding."""
from pathlib import Path
import gzip,hashlib,json,sys
import numpy as np
from scipy.spatial import cKDTree
import canopy_fbx as F
from verify_pine_material_native import canonical

ROOT=Path(__file__).resolve().parents[2]
p=json.loads((ROOT/'scripts/game/pier_structure.json').read_text());source=ROOT/p['source_directory'];m=json.loads((source/'manifest.json').read_text())
file=ROOT/'gates/mcp/pier-structure-readback-1/readback.json.gz';receipt=json.loads((file.parent/'result.json').read_text())
assert receipt['result']=='PIER_STRUCTURE_READBACK_PASS' and receipt['readback']['sha256']==hashlib.sha256(file.read_bytes()).hexdigest()
native=json.loads(gzip.decompress(file.read_bytes()));rows=[]
for lod,row in enumerate(native['lods']):
    e=np.load(source/(m['lods'][lod]['name']+'.npz'));fbx=source/(m['lods'][lod]['name']+'.fbx');f=F.parse(fbx)
    assert np.array_equal(f['faces'],e['faces']) and np.array_equal(f['material_indices'],e['roles']) and np.array_equal(f['corner_normals'],e['normals'])
    points=f['vertices_cm']*[1,-1,1];unique,source_ids=np.unique(points,axis=0,return_inverse=True);tree=cKDTree(unique)
    uv=e['uv'].reshape(-1,3,2).copy();uv[:,:,1]=np.float32(1)-uv[:,:,1]
    expected_render=np.concatenate([points[e['faces']],e['normals'].reshape(-1,3,3)*[1,-1,1],uv],axis=2)
    expected_source=np.concatenate([points[e['faces']],uv],axis=2)
    parts=[];roles=[]
    for s in row['render_sections']:
        a=np.asarray(s['vertices'])[np.array(s['indices'])].reshape(-1,3,8);parts.append(a);roles.extend([s['slot']]*len(a))
    rendered=np.concatenate(parts);actual_roles=np.array(roles);stored=np.asarray(row['source_triangles'])
    errors={}
    for label,actual,wanted,role in [('render',rendered,expected_render,actual_roles),('source',stored,expected_source,None)]:
        distance,ids=tree.query(actual[:,:,:3].reshape(-1,3));assert distance.max()<.02
        if role is None:
            bytriangle={tuple(sorted(k)):r for k,r in zip(source_ids[e['faces']],e['roles'])}
            assert len(bytriangle)==len(e['faces']);role=np.array([bytriangle[tuple(sorted(k))] for k in ids.reshape(-1,3)])
        keys,want,cross=canonical(source_ids[e['faces']],e['roles'],wanted)
        akeys,observed,across=canonical(ids.reshape(-1,3),role,actual)
        assert np.array_equal(keys,akeys) and (np.sum(cross*across,axis=1)>0).all()
        pos=float(np.abs(observed[:,:,:3]-want[:,:,:3]).max());uv_error=float(np.abs(observed[:,:,-2:]-want[:,:,-2:]).max())
        assert pos<.02 and uv_error<2e-6
        errors[label]=dict(position_cm=pos,uv_error=uv_error,triangles=len(actual),roles_topology_winding=True)
        if label=='render':
            normal=float(np.abs(observed[:,:,3:6]-want[:,:,3:6]).max());assert normal<.02;errors[label]['normal_component_error']=normal
    # Blender's default FBX colour export encodes its source linear Color as sRGB.
    # Compare the actual serialized values, clipped/quantized by Unreal's 8-bit
    # colour storage. Do not claim native floats equal original Blender linear RGB.
    root,_=sys.modules['_canopy_binary_fbx.parse_fbx'].parse(str(fbx));g=next(x for x in F.child(root,'Objects').elems if x.id==b'Geometry');c=F.child(g,'LayerElementColor')
    assert F.child(c,'MappingInformationType').props[0]==b'ByPolygonVertex' and F.child(c,'ReferenceInformationType').props[0]==b'IndexToDirect'
    colors=np.asarray(F.child(c,'Colors').props[0]).reshape(-1,4)[np.asarray(F.child(c,'ColorIndex').props[0])]
    expected_colors=np.concatenate([points[f['faces'].ravel()],np.clip(colors,0,1)],axis=1)
    expected_colors=np.unique(expected_colors,axis=0);scale=np.array([.02]*3+[1/255+.00001]*4)
    for kind,value in row['vertex_colours'].items():
        actual=np.array(value);distance,index=cKDTree(expected_colors/scale).query(actual/scale);delta=np.abs(actual-expected_colors[index])
        assert (delta[:,:3]<.02).all() and (delta[:,3:]<=1/255+.00001).all()
        _,index=cKDTree(actual/scale).query(expected_colors/scale);reverse=np.abs(expected_colors-actual[index])
        assert (reverse[:,:3]<.02).all() and (reverse[:,3:]<=1/255+.00001).all()
        errors[kind+'_colours']=dict(native_vertices=len(actual),maximum_channel_error=float(max(delta[:,3:].max(),reverse[:,3:].max())),serialized_FBX_sRGB_with_8bit_storage=True)
    rows.append(dict(lod=lod,checks=errors))
package=ROOT/'unreal/SeaplaneVR/Content'/p['destination'].removeprefix('/Game/')/(p['mesh']+'.uasset')
digest=hashlib.sha256(package.read_bytes()).hexdigest();imported=json.loads((ROOT/'gates/mcp/pier-structure-import-1/result.json').read_text())
assert imported['packages'][package.relative_to(ROOT/'unreal/SeaplaneVR/Content').as_posix()]==digest
out=ROOT/'gates/pier-structure/native-readback-check.json';assert not out.exists()
report=dict(result='PASS',mesh_sha256=digest,lods=rows,scope='All native LOD positions/UVs/oriented topology/material roles/render normals and serialized FBX vertex colours. No source-linear colour, render tangent, visual or stereo acceptance.',AAA_accepted=False)
out.write_text(json.dumps(report,indent=2));print(json.dumps(report))

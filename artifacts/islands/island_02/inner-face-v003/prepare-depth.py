"""Regenerate the complete optical input for the two-section cliff candidate."""
from pathlib import Path
import hashlib,json,runpy,shutil
import numpy as np
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
HERE=ROOT/'artifacts/islands/island_02/inner-face-v003'
OLD=HERE.parent/'massing-v032'
INPUT=HERE/'depth-inputs-v2'
def read(p):return json.loads(p.read_text())
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):
    assert not p.exists(),p
    p.write_text(json.dumps(v,separators=(',',':'))+'\n')

def run():
    source=HERE/'DriftwoodCove_InnerFace.blend';source_sha=read(HERE/'manifest.json')['source_sha256']
    assert sha(source)==source_sha=='6c524f73588c8572dd79afec1d132ad53d68c00e5e26cc2273a4d037556a7365'
    old=read(OLD/'manifest.json');new=read(HERE/'export-manifest.json')
    assert new['source_sha256']==source_sha
    modified={r['name']:r for r in new['meshes']};assert len(modified)==2
    proof=read(OLD/'native-expectations.json');new_proof=read(HERE/'native-expectations.json')
    assert sha(HERE/'native-expectations.json')==new['expectations_sha256']
    fingerprint=runpy.run_path(str(HERE.parent/'shore-contact-v001/topology.py'))['fingerprint']
    for name,row in modified.items():
        path=HERE/(name+'.npz');d=np.load(path)
        native=d['blender_vertices_m']*np.array([100,-100,100],np.float32)
        assert np.array_equal(native,np.asarray(new_proof[name]['vertices_cm']))
        assert len(d['triangles'])==row['triangles']
        topology=fingerprint([(native,d['triangles'])])
        assert topology['unoriented_triangle_positions_sha256']==row['triangle_positions_sha256']
        proof[name]=dict(new_proof[name],source_array_sha256=sha(path),triangles=row['triangles'])
    INPUT.mkdir(exist_ok=False)
    rows=[];origins=[]
    for row in old['meshes']:
        name=row['name'];origin=(HERE if name in modified else OLD)/(name+'.npz')
        target=INPUT/origin.name
        if name in modified:
            d=np.load(origin)
            np.savez_compressed(target,blender_vertices_m=d['blender_vertices_m'],unreal_vertices_cm=d['blender_vertices_m']*np.array([100,-100,100],np.float32),triangles=d['triangles'])
            proof[name]['source_array_sha256']=sha(target)
        else:
            shutil.copyfile(origin,target)
            assert sha(target)==sha(origin)==proof[name]['source_array_sha256']
        d=np.load(target);assert np.array_equal(d['unreal_vertices_cm'],np.asarray(proof[name]['vertices_cm']))
        assert len(d['triangles'])==proof[name]['triangles']
        rows.append(dict(name=name,vertices=len(d['unreal_vertices_cm']),triangles=len(d['triangles'])))
        origins.append(dict(name=name,origin=str(origin),sha256=sha(origin)))
    assert len(rows)==18 and sum(r['triangles'] for r in rows)==1981118
    write(INPUT/'manifest.json',dict(source=str(source),source_sha256=source_sha,meshes=rows,scope='Complete qualified source arrays: two modified inner faces, sixteen exact V32 arrays.',origins=origins))
    write(INPUT/'native-expectations.json',proof)
    p=read(OLD/'runtime-config.json');p['source_directory']='artifacts/islands/island_02/inner-face-v003/depth-inputs-v2'
    write(HERE/'depth-terrain-config.json',p)
    q=read(OLD/'depth-config.json');q.update(terrain_config='artifacts/islands/island_02/inner-face-v003/depth-terrain-config.json',source_directory='artifacts/islands/island_02/inner-face-v003/depth-optics',native_expectations_sha256=sha(INPUT/'native-expectations.json'),stage='INNER_FACE_V3_COMPLETE_OPTICAL_COMPARISON')
    write(HERE/'depth-config.json',q)
    runpy.run_path(str(ROOT/'scripts/game/prepare_new_island_water_depth.py'))['main'](HERE/'depth-config.json')
    a=np.load(OLD/'depth-optics/depth.npz');b=np.load(HERE/'depth-optics/depth.npz');assert set(a.files)==set(b.files)
    comparisons=[]
    for key in a.files:
        assert np.array_equal(a[key],b[key]),key
        comparisons.append(dict(array=key,exact=True,differing_values=0))
    image_sha=sha(HERE/'depth-optics/T_Island02_Bathymetry.png');assert image_sha==sha(OLD/'depth-optics/T_Island02_Bathymetry.png')
    result=dict(result='INNER_FACE_V3_COMPLETE_DEPTH_EXACT_TO_V32',source_sha256=source_sha,meshes=18,triangles=1981118,arrays=comparisons,image_sha256=image_sha,helper_sha256=sha(Path(__file__)),scope='Full source regeneration, including rebuilt internal caps, with unchanged sampling, filtering and encoding. Existing ShoreDepth_V1 remains correct for this candidate.')
    write(HERE/'bathymetry-equivalence.json',result);print(json.dumps(result))
if __name__=='__main__':run()

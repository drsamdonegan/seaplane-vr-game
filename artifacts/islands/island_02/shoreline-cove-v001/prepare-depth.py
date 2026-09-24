"""Regenerate all optical inputs for the actually exported shape, without native changes."""
from pathlib import Path
import hashlib,json,runpy
import numpy as np
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;OLD=H.parent/'massing-v034'
def read(p):return json.loads(p.read_text())
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,r):
    assert not p.exists();p.write_text(json.dumps(r,separators=(',',':'))+'\n')
def main():
    source=H/'DriftwoodCove_ShorelineCove.blend';manifest=read(H/'manifest.json');export=read(H/'export-manifest.json')
    assert sha(source)==manifest['source_sha256']==export['source_sha256']
    assert sha(H/'native-expectations.json')==export['expectations_sha256']
    exported=read(H/'native-expectations.json');rows={r['name']:r for r in export['meshes']};assert len(rows)==16
    fingerprint=runpy.run_path(str(H.parent/'shore-contact-v001/topology.py'))['fingerprint']
    inputs=H/'depth-inputs';inputs.mkdir(exist_ok=False);proof={};records=[]
    for row in manifest['records']:
        name=row['name'];origin=H/(name+'.npz');d=np.load(origin);v=d['blender_vertices_m'];f=d['triangles'];native=v*np.array([100,-100,100],np.float32)
        if name in rows:
            assert np.array_equal(native,np.asarray(exported[name]['vertices_cm']))
            assert fingerprint([(native,f)])['unoriented_triangle_positions_sha256']==rows[name]['triangle_positions_sha256']
        else:
            old=np.load(OLD/(name+'.npz'));assert np.array_equal(v,old['blender_vertices_m']) and np.array_equal(f,old['triangles'])
        target=inputs/origin.name;np.savez_compressed(target,blender_vertices_m=v,unreal_vertices_cm=native,triangles=f)
        proof[name]=dict(vertices_cm=native.tolist(),triangles=len(f),source_array_sha256=sha(target))
        records.append(dict(name=name,vertices=len(v),triangles=len(f),origin_array_sha256=sha(origin)))
    assert len(records)==18 and sum(x['triangles'] for x in records)==1981118
    write(inputs/'manifest.json',dict(source=str(source),source_sha256=sha(source),meshes=records,scope='Complete shore-cove source:16 modified meshes match export expectations;arch and sector08 match canonical geometry.'))
    write(inputs/'native-expectations.json',proof)
    terrain=read(OLD/'runtime-config.json');terrain['source_directory']=inputs.relative_to(ROOT).as_posix();write(H/'depth-terrain-config.json',terrain)
    q=read(OLD/'water-shore-config.json')
    allowed=('feature_id','size','bounds_local_cm','maximum_depth_cm','uncovered_depth_cm','filter_sigma_pixels','border_blend_uv','minimum_ray_cosine')
    q={k:q[k] for k in allowed};q.update(terrain_config=(H/'depth-terrain-config.json').relative_to(ROOT).as_posix(),source_directory=(H/'depth-optics').relative_to(ROOT).as_posix(),native_expectations_sha256=sha(inputs/'native-expectations.json'),stage='SHORE_COVE_COMPLETE_OPTICAL_REGENERATION')
    write(H/'depth-config.json',q)
    runpy.run_path(str(ROOT/'scripts/game/prepare_new_island_water_depth.py'))['main'](H/'depth-config.json')
    before=np.load(OLD/'depth-optics/depth.npz');after=np.load(H/'depth-optics/depth.npz');comparisons=[]
    for key in before.files:
        a=before[key];b=after[key];row=dict(array=key,differing_values=int(np.count_nonzero(a!=b)))
        if key!='coverage':row['maximum_difference_cm']=float(np.max(abs(a.astype(float)-b.astype(float))))
        comparisons.append(row)
    result=dict(result='SHORE_COVE_COMPLETE_OPTICAL_INPUTS_REGENERATED',source_sha256=sha(source),image_sha256=sha(H/'depth-optics/T_Island02_Bathymetry.png'),arrays_sha256=sha(H/'depth-optics/depth.npz'),meshes=18,triangles=1981118,comparison=comparisons,native_bound=False,scope='Candidate optical source ready; no material or texture import/binding performed.')
    write(H/'bathymetry-comparison.json',result);print(json.dumps(result))
if __name__=='__main__':main()

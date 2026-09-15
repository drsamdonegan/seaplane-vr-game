"""Derive changed outcrop ground boundaries in the existing atlas; Blender MCP only."""
from pathlib import Path
import gzip, hashlib, json, runpy
import bpy
import numpy as np

ROOT = Path('C:/Users/User/Desktop/seaplane-vr-game')
FOLDER = ROOT/'artifacts/islands/island_02/ground-feather-v002'
OLD = FOLDER.parent/'ground-feather-v001'
SOURCE = FOLDER.parent/'rim-v024/DriftwoodCove_Rim.blend'
SOURCE_SHA = '82fe070079750cfea65101dd283d05028263f41db493ac8ed915eb64858d92a7'
NAMES = ['SM_Island02_Sector_08', 'SM_Island02_Sector_09']

def sha(p):
    with Path(p).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def main():
    assert Path(bpy.data.filepath).resolve() == SOURCE.resolve()
    assert not bpy.data.is_dirty and sha(SOURCE) == SOURCE_SHA and len(bpy.data.objects) == 840
    assert not (FOLDER/'manifest.json').exists()
    previous = json.loads((OLD/'manifest.json').read_text())
    assert sha(OLD/'GroundBoundaryDistance.png') == previous['texture_sha256']
    helper = ROOT/'scripts/game/author_new_island_ground_feather.py'
    # The historical manifest predates the packed-image reopen repair. Pin the
    # inspected, committed helper used here separately; do not rewrite that history.
    assert sha(helper) == '38d7b2c60a796f070ec46e73dfdae6f259121ac0396a7190604bc9f2d671d958'
    api = runpy.run_path(str(helper))
    resolution = previous['resolution']; low = np.array(previous['atlas_min_local_cm'])
    step = previous['texel_cm']

    def raster(vertices, triangles):
        pixels = (vertices-low)/step-.5
        mask = np.zeros((resolution, resolution), dtype=bool)
        for indices in triangles:
            a,b,c = pixels[indices]
            lo = np.maximum(np.floor(np.minimum(np.minimum(a,b),c)).astype(int),0)
            hi = np.minimum(np.ceil(np.maximum(np.maximum(a,b),c)).astype(int),resolution-1)
            if np.any(hi < lo):
                continue
            y,x = np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
            def edge(u,v):
                return (v[0]-u[0])*(y-u[1])-(v[1]-u[1])*(x-u[0])
            e0,e1,e2 = edge(a,b),edge(b,c),edge(c,a)
            inside = ((e0>=-1e-7)&(e1>=-1e-7)&(e2>=-1e-7))|((e0<=1e-7)&(e1<=1e-7)&(e2<=1e-7))
            mask[lo[1]:hi[1]+1,lo[0]:hi[0]+1] |= inside
        return mask

    baseline = np.zeros((resolution,resolution),dtype=bool)
    unchanged = baseline.copy(); old_changed = baseline.copy(); pins = {}
    for path,digest in previous['source_pins'].items():
        if not path.endswith('.json.gz'):
            continue
        assert sha(path) == digest
        pins[path] = digest
        data = json.loads(gzip.decompress(Path(path).read_bytes()))
        mask = raster(np.asarray(data['vertices_cm'])[:,:2], np.asarray(data['triangles']).reshape(-1,3))
        baseline |= mask
        if any(name in path for name in NAMES):
            old_changed |= mask
        else:
            unchanged |= mask
    old = np.load(OLD/'distance-proof.npz')
    assert np.array_equal(baseline, old['inside']), 'Reconstructed baseline must exactly match qualified atlas'
    candidate = unchanged.copy(); new_changed = baseline & False; roles=[]
    for name in NAMES:
        obj = bpy.data.objects[name]; mesh=obj.data
        assert [m.name for m in mesh.materials] == ['Island02_rock','Island02_sand','Island02_ground','Island02_seabed']
        assert np.array_equal(np.asarray(obj.matrix_world),np.eye(4))
        vertices = np.empty(len(mesh.vertices)*3,dtype=np.float32);mesh.vertices.foreach_get('co',vertices)
        vertices = vertices.reshape(-1,3)*np.array([100,-100,100],dtype=np.float32)
        mesh.calc_loop_triangles()
        triangles = np.array([list(t.vertices) for t in mesh.loop_triangles if t.material_index==2],dtype=np.int32)
        mask = raster(vertices[:,:2],triangles);candidate |= mask;new_changed |= mask
        roles.append(dict(name=name,ground_triangles=len(triangles),ground_pixels=int(mask.sum())))
    sample=np.ones((9,11),dtype=bool);sample[0,:]=False;sample[:,0]=False;sample[4,5]=False
    tested=api['distance'](sample);empty=np.argwhere(~sample)
    brute=np.array([[np.min(np.sum((empty-[y,x])**2,axis=1))**.5 for x in range(11)] for y in range(9)])
    assert np.max(np.abs(tested-brute))<1e-10
    dist=api['distance'](candidate)*step/100
    encoded=np.rint(np.clip(dist/previous['distance_range_m'],0,1)*255).astype(np.uint8)
    changed=baseline != candidate; coordinates=np.argwhere(changed)
    assert len(coordinates)>0
    # A clipped 16m distance field cannot change more than 16m from changed coverage.
    reach=api['distance'](~changed)*step/100
    outside=reach > previous['distance_range_m'] + step/100
    assert np.array_equal(encoded[outside],old['encoded'][outside])
    assert not np.any(encoded[~candidate])
    probes=[]
    for x,y in [(-8.0165987,272.5995789),(-19.6885452,272.6809692),(-29.1985474,264.5343628),(-44.5047722,261.1112061),(-56.3220215,257.5020142),(-60.7054291,246.1949921)]:
        px,py=np.clip(np.floor((np.array([x,y])*100-low)/step).astype(int),0,resolution-1)
        def fade(d):
            t=float(np.clip((d-2)/5,0,1));return t*t*(3-2*t)
        probes.append(dict(local_xy_m=[x,y],old_distance_m=float(old['distance_m'][py,px]),new_distance_m=float(dist[py,px]),old_soil_factor=fade(old['distance_m'][py,px]),new_soil_factor=fade(dist[py,px])))
    texture=FOLDER/'GroundBoundaryDistance.png';api['png'](texture,encoded)
    np.savez_compressed(FOLDER/'distance-proof.npz',inside=candidate,distance_m=dist,encoded=encoded,changed_coverage=changed,unchanged_region=outside)
    # Keep a texture-only derivative. The full V24 source on disk is never overwritten.
    bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True)
    image=bpy.data.images.load(str(texture),check_existing=False);image.colorspace_settings.name='Non-Color';image.use_fake_user=True;image.pack()
    pixels=np.asarray(image.pixels[:]).reshape(resolution,resolution,4)[:,:,0][::-1]
    png_error=float(np.max(np.abs(pixels-encoded/255)));assert png_error<1e-6
    record=dict(result='OUTCROP_BOUNDARY_SOURCE_PASS',terrain_source=str(SOURCE),terrain_sha256=SOURCE_SHA,
        previous_manifest_sha256=sha(OLD/'manifest.json'),previous_texture_sha256=previous['texture_sha256'],
        distance_helper_sha256=sha(helper),historical_author_sha256=previous['author_sha256'],
        previous_proof_sha256=sha(OLD/'distance-proof.npz'),source_pins=pins,roles=roles,
        scope='Only sector08/09 ground footprint replaced; other15 ground footprints exactly preserved. Geometry and822poses unchanged.',
        atlas_min_local_cm=previous['atlas_min_local_cm'],atlas_max_local_cm=previous['atlas_max_local_cm'],
        world_origin_cm=previous['world_origin_cm'],world_to_local_xy=previous['world_to_local_xy'],
        resolution=resolution,texel_cm=step,distance_range_m=16,fade_m=[2,7],
        changed_coverage_pixels=int(changed.sum()),changed_encoded_pixels=int((encoded!=old['encoded']).sum()),
        unchanged_region_pixels=int(outside.sum()),unchanged_region_encoded_exact=True,
        changed_bounds_pixels=[coordinates.min(0).tolist(),coordinates.max(0).tolist()],probes=probes,
        baseline_raster_exact=True,brute_force_max_error=float(np.max(np.abs(tested-brute))),png_readback_max_error=png_error,
        texture_sha256=sha(texture),proof_sha256=sha(FOLDER/'distance-proof.npz'),author_sha256=sha(__file__))
    text=bpy.data.texts.new('GroundBoundaryRecipe.json');text.use_fake_user=True;text.write(json.dumps(record,indent=2))
    blend=FOLDER/'DriftwoodCove_GroundBoundary.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(blend),use_scripts=False,load_ui=False)
    retained=bpy.data.images.get('GroundBoundaryDistance.png')
    assert not bpy.data.is_dirty and not bpy.data.objects and retained and retained.packed_file and retained.use_fake_user
    assert list(retained.size)==[resolution,resolution]
    reopened=np.asarray(retained.pixels[:]).reshape(resolution,resolution,4)[:,:,0][::-1]
    assert np.max(np.abs(reopened-encoded/255))<1e-6 and sha(SOURCE)==SOURCE_SHA
    record.update(source=str(blend),source_sha256=sha(blend),packed_image_reopen_verified=True)
    (FOLDER/'manifest.json').write_text(json.dumps(record,indent=2)+'\n')
    return record

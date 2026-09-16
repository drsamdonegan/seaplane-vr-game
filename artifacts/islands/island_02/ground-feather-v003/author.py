"""Regenerate all current ground footprints on the retained atlas; Blender MCP only."""
from pathlib import Path
import hashlib,json,runpy
import bpy,numpy as np

ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');HERE=Path(__file__).parent
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)

def main():
    q=read(HERE/'config.json');source=Path(q['source']);inspection=read(HERE/'source-inspection.json')
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and len(bpy.data.objects)==840
    assert sha(source)==q['source_sha256']==inspection['source_sha256'] and not (HERE/'manifest.json').exists()
    olddir=ROOT/q['previous'];previous=read(olddir/'manifest.json')
    assert sha(olddir/'GroundBoundaryDistance.png')==previous['texture_sha256']
    assert sha(olddir/'distance-proof.npz')==previous['proof_sha256']
    helper=ROOT/'scripts/game/author_new_island_ground_feather.py'
    assert sha(helper)=='38d7b2c60a796f070ec46e73dfdae6f259121ac0396a7190604bc9f2d671d958'
    api=runpy.run_path(str(helper));n=previous['resolution'];lo=np.array(previous['atlas_min_local_cm']);step=previous['texel_cm']
    old=np.load(olddir/'distance-proof.npz');inside=np.zeros((n,n),bool);rows=[];pins={};arrays=[]
    for row in inspection['rows']:
        path=HERE/'ground-inputs'/(row['name']+'.npz');assert sha(path)==row['source_array_sha256'];pins[str(path)]=sha(path)
        data=np.load(path);pixels=(data['vertices_cm'][:,:2]-lo)/step-.5;mask=np.zeros_like(inside)
        for indices in data['triangles']:
            a,b,c=pixels[indices];lower=np.maximum(np.floor(np.minimum(np.minimum(a,b),c)).astype(int),0)
            upper=np.minimum(np.ceil(np.maximum(np.maximum(a,b),c)).astype(int),n-1)
            if np.any(upper<lower):continue
            y,x=np.mgrid[lower[1]:upper[1]+1,lower[0]:upper[0]+1]
            def edge(u,v):return (v[0]-u[0])*(y-u[1])-(v[1]-u[1])*(x-u[0])
            e0,e1,e2=edge(a,b),edge(b,c),edge(c,a)
            covered=((e0>=-1e-7)&(e1>=-1e-7)&(e2>=-1e-7))|((e0<=1e-7)&(e1<=1e-7)&(e2<=1e-7))
            mask[lower[1]:upper[1]+1,lower[0]:upper[0]+1]|=covered
        inside|=mask;arrays.append(data);rows.append(dict(name=row['name'],triangles=len(data['triangles']),ground_pixels=int(mask.sum())))
    sample=np.ones((9,11),bool);sample[0,:]=False;sample[:,0]=False;sample[4,5]=False;empty=np.argwhere(~sample)
    brute=np.array([[np.min(np.sum((empty-[y,x])**2,axis=1))**.5 for x in range(11)] for y in range(9)])
    error=float(np.max(np.abs(api['distance'](sample)-brute)));assert error<1e-10
    dist=api['distance'](inside)*step/100;encoded=np.rint(np.clip(dist/16,0,1)*255).astype(np.uint8)
    changed=inside!=old['inside'];assert changed.any() and not np.any(encoded[~inside])
    reach=api['distance'](~changed)*step/100;outside=reach>16+step/100
    assert np.array_equal(encoded[outside],old['encoded'][outside])
    # Bilinear LOD0 samples at source triangle centres estimate mask capacity only,
    # not final pixel coverage (noise, lighting, occlusion and mip selection remain native).
    def sample_texture(image,centres):
        uv=(centres[:,:2]*100-lo)/step-.5;uv=np.clip(uv,0,n-1);p=np.floor(uv).astype(int);f=uv-p;r=np.minimum(p+1,n-1)
        a=image[p[:,1],p[:,0]]*(1-f[:,0])+image[p[:,1],r[:,0]]*f[:,0]
        b=image[r[:,1],p[:,0]]*(1-f[:,0])+image[r[:,1],r[:,0]]*f[:,0]
        return (a*(1-f[:,1])+b*f[:,1])*16/255
    totals=dict(area_m2=0.,old_edge_capacity_m2=0.,new_edge_capacity_m2=0.,old_edge_slope_capacity_m2=0.,new_edge_slope_capacity_m2=0.)
    for row,data in zip(rows,arrays):
        a=data['area_m2'];s=smooth(.86,.97,data['centroid_normal_z']);before=smooth(2,7,sample_texture(old['encoded'],data['centres_m']));after=smooth(2,7,sample_texture(encoded,data['centres_m']))
        values=dict(area_m2=float(a.sum()),old_edge_capacity_m2=float(np.sum(a*before)),new_edge_capacity_m2=float(np.sum(a*after)),old_edge_slope_capacity_m2=float(np.sum(a*before*s)),new_edge_slope_capacity_m2=float(np.sum(a*after*s)))
        row.update(values)
        for k,v in values.items():totals[k]+=v
    texture=HERE/'GroundBoundaryDistance.png';api['png'](texture,encoded)
    proof=HERE/'distance-proof.npz';np.savez_compressed(proof,inside=inside,distance_m=dist,encoded=encoded,changed_coverage=changed,unchanged_region=outside)
    record={k:previous[k] for k in ('atlas_min_local_cm','atlas_max_local_cm','world_origin_cm','world_to_local_xy','resolution','texel_cm','distance_range_m','fade_m')}
    record.update(result='CURRENT_GROUND_BOUNDARY_SOURCE_PASS',terrain_source=str(source),terrain_sha256=q['source_sha256'],terrain_geometry_sha256=q['terrain_source_sha256'],source_pins=pins,roles=rows,capacity_estimates=totals,
        scope='All17 exact current terrain ground footprints. Existing atlas mapping and shader unchanged. Source geometry and822plants unchanged.',
        previous_manifest_sha256=sha(olddir/'manifest.json'),previous_texture_sha256=previous['texture_sha256'],previous_proof_sha256=sha(olddir/'distance-proof.npz'),inspection_sha256=sha(HERE/'source-inspection.json'),
        distance_helper_sha256=sha(helper),author_sha256=sha(__file__),changed_coverage_pixels=int(changed.sum()),added_coverage_pixels=int((inside&~old['inside']).sum()),removed_coverage_pixels=int((~inside&old['inside']).sum()),
        changed_encoded_pixels=int((encoded!=old['encoded']).sum()),unchanged_region_pixels=int(outside.sum()),unchanged_region_encoded_exact=True,brute_force_max_error=error,texture_sha256=sha(texture),proof_sha256=sha(proof))
    assert not bpy.data.is_dirty and sha(source)==q['source_sha256']
    bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True)
    image=bpy.data.images.load(str(texture),check_existing=False);image.colorspace_settings.name='Non-Color';image.use_fake_user=True;image.pack()
    decoded=np.asarray(image.pixels[:]).reshape(n,n,4)[:,:,0][::-1];record['png_readback_max_error']=float(np.max(np.abs(decoded-encoded/255)));assert record['png_readback_max_error']<1e-6
    text=bpy.data.texts.new('GroundBoundaryRecipe.json');text.use_fake_user=True;text.write(json.dumps(record,indent=2))
    blend=HERE/'DriftwoodCove_GroundBoundary.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(blend),use_scripts=False,load_ui=False);image=bpy.data.images.get('GroundBoundaryDistance.png')
    assert not bpy.data.is_dirty and not bpy.data.objects and image and image.packed_file and image.use_fake_user and list(image.size)==[n,n]
    assert np.max(np.abs(np.asarray(image.pixels[:]).reshape(n,n,4)[:,:,0][::-1]-encoded/255))<1e-6 and sha(source)==q['source_sha256']
    record.update(source=str(blend),source_sha256=sha(blend),packed_image_reopen_verified=True);(HERE/'manifest.json').write_text(json.dumps(record,indent=2)+'\n')
    return {k:v for k,v in record.items() if k not in ('source_pins','roles')}

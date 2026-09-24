"""Author a physical ground-boundary distance atlas through Blender MCP."""
from pathlib import Path
import gzip,hashlib,json,struct,zlib
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def edt_1d(f):
    n=len(f);v=np.zeros(n,dtype=np.int32);z=np.empty(n+1);d=np.empty(n);k=0;z[0]=-np.inf;z[1]=np.inf
    for q in range(1,n):
        s=((f[q]+q*q)-(f[v[k]]+v[k]*v[k]))/(2*q-2*v[k])
        while s<=z[k]:
            k-=1;s=((f[q]+q*q)-(f[v[k]]+v[k]*v[k]))/(2*q-2*v[k])
        k+=1;v[k]=q;z[k]=s;z[k+1]=np.inf
    k=0
    for q in range(n):
        while z[k+1]<q:k+=1
        d[q]=(q-v[k])**2+f[v[k]]
    return d
def distance(mask):
    f=np.where(mask,1e12,0.0)
    for y in range(f.shape[0]):f[y]=edt_1d(f[y])
    for x in range(f.shape[1]):f[:,x]=edt_1d(f[:,x])
    return np.sqrt(f)
def png(path,pixels):
    h,w=pixels.shape
    def chunk(name,data):return struct.pack('>I',len(data))+name+data+struct.pack('>I',zlib.crc32(name+data)&0xffffffff)
    raw=b''.join(b'\0'+row.tobytes() for row in pixels)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',w,h,8,0,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
def main():
    cfg=read(ROOT/'scripts/game/new_island_ground_feather_v1.json');folder=ROOT/cfg['source_directory']
    assert not bpy.data.is_dirty and not bpy.data.filepath and folder.resolve()==Path(cfg['storage_directory']).resolve() and not any(folder.iterdir())
    inspected=Path(cfg['inspection_directory']);receipt=read(inspected/'result.json')
    assert receipt['result']=='GROUND_STREAK_INSPECT_PASS' and receipt['map_sha256']==cfg['expected_map_sha256']
    # Independent small exact-distance check protects the numeric atlas algorithm.
    sample=np.ones((9,11),dtype=bool);sample[0,:]=False;sample[:,0]=False;sample[4,5]=False
    tested=distance(sample);empty=np.argwhere(~sample)
    brute=np.array([[np.min(np.sum((empty-[y,x])**2,axis=1))**.5 for x in range(11)] for y in range(9)])
    assert np.max(np.abs(tested-brute))<1e-10
    meshes=[];pins={str(inspected/'result.json'):sha(inspected/'result.json')};pose=None
    for actor in read(inspected/'terrain-bindings.json'):
        if not actor['sections']:continue
        if pose is None:pose=actor['pose']
        assert actor['pose']==pose
        for row in actor['sections']:
            path=inspected/row['file'];assert sha(path)==row['sha256'];pins[str(path)]=sha(path)
            d=json.loads(gzip.decompress(path.read_bytes()));meshes.append((np.asarray(d['vertices_cm'])[:,:2],np.asarray(d['triangles']).reshape(-1,3)))
    vertices=np.concatenate([v for v,t in meshes]);low=vertices.min(0)-cfg['margin_cm'];high=vertices.max(0)+cfg['margin_cm']
    span=float(max(high-low));centre=(low+high)/2;low=centre-span/2;high=centre+span/2
    resolution=cfg['resolution'];step=span/resolution;mask=np.zeros((resolution,resolution),dtype=bool)
    for vertices,triangles in meshes:
        pixels=(vertices-low)/step-.5
        for indices in triangles:
            a,b,c=pixels[indices];lo=np.maximum(np.floor(np.minimum(np.minimum(a,b),c)).astype(int),0);hi=np.minimum(np.ceil(np.maximum(np.maximum(a,b),c)).astype(int),resolution-1)
            if np.any(hi<lo):continue
            y,x=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
            def edge(u,v):return (v[0]-u[0])*(y-u[1])-(v[1]-u[1])*(x-u[0])
            e0,e1,e2=edge(a,b),edge(b,c),edge(c,a)
            inside=((e0>=-1e-7)&(e1>=-1e-7)&(e2>=-1e-7))|((e0<=1e-7)&(e1<=1e-7)&(e2<=1e-7))
            mask[lo[1]:hi[1]+1,lo[0]:hi[0]+1]|=inside
    dist=distance(mask)*step/100
    encoded=np.rint(np.clip(dist/cfg['distance_range_m'],0,1)*255).astype(np.uint8)
    assert not np.any(encoded[~mask]) and np.max(dist)>cfg['fade_m'][1]
    file=folder/'GroundBoundaryDistance.png';png(file,encoded)
    np.savez_compressed(folder/'distance-proof.npz',inside=mask,distance_m=dist,encoded=encoded)
    # Keep the derived texture and physical recipe in a clean, versioned Blender source.
    for obj in list(bpy.data.objects):bpy.data.objects.remove(obj,do_unlink=True)
    image=bpy.data.images.load(str(file),check_existing=False);image.colorspace_settings.name='Non-Color';image.use_fake_user=True;image.pack()
    pixels=np.asarray(image.pixels[:]).reshape(resolution,resolution,4)[:,:,0][::-1]
    assert np.max(np.abs(pixels-encoded/255))<1e-6
    text=bpy.data.texts.new('GroundBoundaryRecipe.json');text.use_fake_user=True;text.write(json.dumps(cfg,indent=2))
    source=folder/'DriftwoodCove_GroundBoundary.blend';bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and len(bpy.data.objects)==0
    retained=bpy.data.images.get('GroundBoundaryDistance.png')
    assert retained and retained.packed_file and retained.use_fake_user and list(retained.size)==[resolution,resolution]
    z,w=pose['quaternion_xyzw'][2:];cos=1-2*z*z;sin=2*z*w
    result=dict(result='GROUND_BOUNDARY_SOURCE_PASS',source=str(source),source_sha256=sha(source),texture_sha256=sha(file),
        source_pins=pins,atlas_min_local_cm=low.tolist(),atlas_max_local_cm=high.tolist(),world_origin_cm=pose['location_cm'],
        world_to_local_xy=[[cos,sin],[-sin,cos]],resolution=resolution,texel_cm=step,distance_range_m=cfg['distance_range_m'],
        maximum_distance_m=float(dist.max()),ground_pixels=int(mask.sum()),triangles=sum(len(t) for v,t in meshes),
        fade_m=cfg['fade_m'],packed_image_reopen_verified=True,brute_force_max_error=float(np.max(np.abs(tested-brute))),
        png_readback_max_error=float(np.max(np.abs(pixels-encoded/255))),author_sha256=sha(__file__),scope=cfg['intent'])
    (folder/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');(folder/'authoring-config.json').write_text(json.dumps(cfg,indent=2)+'\n')
    (folder/'authoring-script.py').write_bytes(Path(__file__).read_bytes());return result

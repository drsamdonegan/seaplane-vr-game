"""Blender MCP: refine broad beach-facing stone at physical erosion scale.

Work in the verified CliffStructure8 source chart. Keep heights, connected borders,
the submerged bed and the crown; export separately for reversible native review.
"""
from pathlib import Path
import bpy, bmesh, numpy as np, math, json, hashlib, runpy
from mathutils import Vector, noise
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'artifacts/environment/cliff-structure-v8/CliffStructure.blend'

def smooth(x):
    x = max(0., min(1., float(x)))
    return x*x*(3-2*x)

def main(revision=58):
    out = ROOT / f'artifacts/environment/continuation/cliff-mass-v{revision}'
    assert revision in [58,59,74] and not out.exists()
    cfg = (json.loads((ROOT/'scripts/game/beach_limestone74.json').read_text())
           if revision == 74 else dict(max_edge_m=.5, flatten=.55, broad_gain=1.4,
                                      relief_gain=.72 if revision == 58 else .6))
    assert Path(bpy.data.filepath).resolve() == SOURCE.resolve() and not bpy.data.is_dirty
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == '888a2deb9e40e06b2b07bd387450236055054cb9930344be24a4f82fb6c956d3'
    wall = bpy.data.objects['SM_NAV_InteriorCliff_02_A']
    rows = []
    for angle in np.arange(43., 90.51, .25):
        t = math.radians(angle); direction = Vector((math.cos(t), math.sin(t), 0))
        samples = []
        for z in np.arange(1., 48., .5):
            hit, point, normal, face = wall.ray_cast(Vector((0, 100, float(z))), direction, distance=350)
            if hit: samples.append((z, math.hypot(point.x, point.y-100)))
        if len(samples) > 35:
            q = np.asarray(samples); rows.append((angle, q, np.polyfit(q[:, 0], q[:, 1], 1)))
    assert len(rows) > 100
    stations = np.array([r[0] for r in rows])
    scanfile = ROOT / 'artifacts/environment/coastal-cliff-02-source/coastal_cliff_02_4k.blend'
    with bpy.data.libraries.load(str(scanfile), link=False) as (src, dst): dst.objects = ['coastal_cliff_02_LOD3']
    bpy.context.scene.collection.objects.link(dst.objects[0])
    xs, zs, field, missing = runpy.run_path(str(ROOT/'scripts/game/author_eastern_field.py'))['measured_relief']()
    if revision >= 59:
        # Filter measured discontinuities to the mesh sampling footprint before
        # deformation, rather than leaving saw-tooth edges for normal smoothing.
        for axis, sigma in [(0,1.5),(1,2.5)]:
            radius=math.ceil(sigma*3);t=np.arange(-radius,radius+1);kernel=np.exp(-.5*(t/sigma)**2);kernel/=kernel.sum()
            field=np.apply_along_axis(lambda row:np.convolve(np.pad(row,(radius,radius),mode='edge'),kernel,mode='valid'),axis,field)
    def sample(u, z):
        # Near physical scan scale. A continuous warped chart avoids giant blocks.
        u += 1.7*math.sin(z*.17) + .8*math.sin(u*.071)
        z += .35*math.sin(u*.09)
        a = ((u-xs[0])/(xs[-1]-xs[0])) % 2
        b = ((z-zs[0])/(zs[-1]-zs[0])) % 2
        a = min(a, 2-a)*(len(xs)-1); b = min(b, 2-b)*(len(zs)-1)
        i = min(int(a), len(xs)-2); j = min(int(b), len(zs)-2); x=a-i; y=b-j
        return float((1-x)*((1-y)*field[i,j]+y*field[i,j+1])+x*((1-y)*field[i+1,j]+y*field[i+1,j+1]))
    def relief(u, z):

        # Unequal chart phases retain the previously reviewed rear-wall treatment
        # at near physical scale without stretching one scan across the whole face.
        k = math.floor(u/6); t = smooth((u/6-k))
        def patch(index):
            h = (math.sin(index*127.1+31.7)*43758.5453) % 1
            g = (math.sin(index*269.5+71.3)*15731.743) % 1
            return sample(u/.8 + h*37, z/.7 + g*19)
        return patch(k)*(1-t)+patch(k+1)*t
    candidate = wall.copy(); candidate.data = wall.data.copy(); candidate.name = 'SM_CliffMass_Beach02A'
    bpy.context.scene.collection.objects.link(candidate); mesh = candidate.data
    bm = bmesh.new(); bm.from_mesh(mesh)
    for _ in range(3):
        edges = [e for e in bm.edges if e.calc_length() > cfg['max_edge_m'] and all(.5 < v.co.z < 47 for v in e.verts)]
        bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True)
    bmesh.ops.poke(bm, faces=[f for f in bm.faces if len(f.verts)>3], center_mode='MEAN_WEIGHTED')
    bm.verts.ensure_lookup_table(); bm.verts.index_update()
    boundary = sorted({v.index for e in bm.edges if e.is_boundary for v in e.verts})
    bm.to_mesh(mesh); bm.free(); mesh.update()
    before = np.array([v.co[:] for v in mesh.vertices]); after = before.copy(); weights = np.zeros(len(before))
    kd = KDTree(len(boundary))
    for n, i in enumerate(boundary): kd.insert(Vector(before[i]), n)
    kd.balance()
    for i, (x,y,z) in enumerate(before):
        if z <= 1 or z >= 46: continue
        angle = math.degrees(math.atan2(y-100,x)); radius = math.hypot(x,y-100)
        if angle < stations[0] or angle > stations[-1]: continue
        _, _, distance = kd.find(Vector((x,y,z)))
        weight = smooth((distance-2)/5)*smooth((z-1)/4)
        if not weight: continue
        j = min(max(int(np.searchsorted(stations, angle))-1,0),len(rows)-2)
        a,b = rows[j:j+2]; t = float(np.clip((angle-a[0])/(b[0]-a[0]),0,1))
        top = (1-t)*a[1][-1,0]+t*b[1][-1,0]
        weight *= smooth((top-z)/5)
        if not weight: continue
        direction = Vector((x/radius,(y-100)/radius,0))
        hit, point, normal, face = wall.ray_cast(Vector((0,100,float(z))), direction, distance=350)
        if not hit or abs(math.hypot(point.x,point.y-100)-radius) > .12: continue
        fitted = (1-t)*np.polyval(a[2],z)+t*np.polyval(b[2],z)
        u = math.radians(angle-43)*radius*.7
        broad = cfg['broad_gain']*noise.noise(Vector((u/11,z/17,8.41)))
        delta = cfg['flatten']*(fitted-radius) + broad + cfg['relief_gain']*relief(u,z)
        delta = 7*math.tanh(delta/7)
        target = radius+weight*delta
        after[i,:2] = (x*target/radius,100+(y-100)*target/radius); weights[i]=weight
    assert np.array_equal(before[:,2],after[:,2]) and np.array_equal(before[boundary],after[boundary])
    mesh.vertices.foreach_set('co',after.ravel())
    for name in ['custom_normal','sharp_edge']:
        attr=mesh.attributes.get(name)
        if attr: mesh.attributes.remove(attr)
    for face in mesh.polygons: face.use_smooth=True
    mesh.update()
    assert all(p.area > 1e-10 for p in mesh.polygons)
    if revision >= 58:
        # Sediment blending has zero weight above -2.5m. Retain the lighter
        # limestone shader there instead of evaluating the complete seabed graph.
        dry = mesh.materials[0]
        wet = dry.copy(); wet.name = 'BeachCliff_SubmergedSediment'
        mesh.materials.clear(); mesh.materials.append(dry); mesh.materials.append(wet)
        for face in mesh.polygons:
            face.material_index = int(min(mesh.vertices[v].co.z for v in face.vertices) < -2.5)
    for obj in list(bpy.data.objects):
        if obj not in {wall,candidate}: bpy.data.objects.remove(obj,do_unlink=True)
    for image in bpy.data.images:
        if image.filepath: image.filepath=bpy.path.abspath(image.filepath)
    out.mkdir(parents=True)
    np.savez_compressed(out/'shape-comparison.npz',before=before,after=after,boundary=boundary,weights=weights)
    result=dict(result='SOURCE_CANDIDATE',original_object=wall.name,candidate_object=candidate.name,
                source=str(SOURCE.relative_to(ROOT)),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                scan_sha256=hashlib.sha256(scanfile.read_bytes()).hexdigest(),scan_grid=list(field.shape),scan_missing=missing,
                vertices=len(mesh.vertices),triangles=len(mesh.polygons),uv_channels=len(mesh.uv_layers),
                boundary_vertices=len(boundary),all_heights_preserved=True,boundary_positions_preserved=True,
                changed_vertices=int(np.count_nonzero(weights)),max_displacement_m=float(np.linalg.norm(after-before,axis=1).max()),
                material_sections=[sum(f.material_index == i for f in mesh.polygons) for i in range(len(mesh.materials))],
                settings=cfg,
                scope='Beach-facing wall reduction of giant smooth relief with near-scale measured erosion; native visual/collision review pending.')
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'CliffMass.blend'))
    return result

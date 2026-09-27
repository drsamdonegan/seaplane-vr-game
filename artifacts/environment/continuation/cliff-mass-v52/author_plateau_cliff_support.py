"""Blender MCP: one continuous deformation across three adjoining cliff surfaces."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,runpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/continuation/cliff-mass-v50'
SOURCES=[
    ('artifacts/environment/continuation/cliff-mass-v49/CliffMass.blend','SM_CliffMass_EntranceUpper','ab1a6341b6902f4445abb5567d0d5b67ce448a4a6bfb607559fc13418680e0f7'),
    ('artifacts/environment/cliff-mass-v38/CliffMass.blend','SM_CliffMass_OuterFront_R','8350f3d5959a2ae00d7ab3c230f3544e358fb0833f0eecb8fab8d3e5f61e49c1'),
    ('artifacts/environment/lagoon-reshape-v1/LagoonReshape.blend','SM_NAV_Plateau_R','ce5d3d8bb1fade00d722bfd34b61cc5261be2aaea8084495796ee2fdf3f0423a'),
]

def smooth(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)

def main(revision=50):
    global OUT
    assert revision in [50,51,52]
    OUT=ROOT/f'artifacts/environment/continuation/cliff-mass-v{revision}'
    assert Path(bpy.data.filepath).resolve()==(ROOT/SOURCES[0][0]).resolve() and not bpy.data.is_dirty
    assert not OUT.exists()
    sources=SOURCES+[('artifacts/environment/cliff-mass-v35/CliffMass.blend','SM_CliffMass_Cave_R','5301e538f469641d53cb1130f0a2a83264fec3b1356f84198114df31a4c53f94')] if revision==52 else SOURCES
    source_hashes={}
    for path,name,want in sources:
        sha=hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
        assert sha==want,(path,sha)
        source_hashes[path]=sha
        if name not in bpy.data.objects:
            with bpy.data.libraries.load(str(ROOT/path),link=False) as (src,dst):dst.objects=[name]
            bpy.context.scene.collection.objects.link(dst.objects[0])
    originals=[bpy.data.objects[name] for _,name,_ in sources]
    # Measure the most seaward upper contour. Its smoothed envelope supplies
    # supporting mass below the large ledges instead of pulling their tips inward.
    xs=np.arange(94,216.01,.5);front=[]
    for x in xs:
        ys=[]
        for z in np.arange(27,39.01,.5):
            for obj in originals:
                hit,p,n,f=obj.ray_cast(Vector((float(x),-450,float(z))),Vector((0,1,0)),distance=200)
                if hit:ys.append(p.y)
        front.append(min(ys) if ys else np.nan)
    front=np.array(front);valid=np.isfinite(front);assert valid.sum()>180
    front=np.interp(xs,xs[valid],front[valid])
    offsets=np.arange(-16,17);kernel=np.exp(-.5*(offsets/6)**2);kernel/=kernel.sum()
    envelope=np.convolve(np.pad(front,(16,16),mode='edge'),kernel,mode='valid')

    if revision in [51,52]:
        scanfile=ROOT/'artifacts/environment/coastal-cliff-02-source/coastal_cliff_02_4k.blend'
        with bpy.data.libraries.load(str(scanfile),link=False) as (src,dst):dst.objects=['coastal_cliff_02_LOD3']
        bpy.context.scene.collection.objects.link(dst.objects[0])
        scan_x,scan_z,field,missing=runpy.run_path(str(ROOT/'scripts/game/author_eastern_field.py'))['measured_relief']()
    def measured(x,z):
        if revision==50:return np.zeros_like(x)
        u=((x*.7/1.35+27.8+.22*z-scan_x[0])/(scan_x[-1]-scan_x[0]))%2;u=np.where(u<=1,u,2-u)
        v=((z/.95-scan_z[0])/(scan_z[-1]-scan_z[0]))%2;v=np.where(v<=1,v,2-v)
        ix=u*(len(scan_x)-1);iz=v*(len(scan_z)-1);i=np.minimum(ix.astype(int),len(scan_x)-2);j=np.minimum(iz.astype(int),len(scan_z)-2);a=ix-i;b=iz-j
        return .6/.7*((1-a)*((1-b)*field[i,j]+b*field[i,j+1])+a*((1-b)*field[i+1,j]+b*field[i+1,j+1]))

    def deform(v):
        x,y,z=v.T;target=np.interp(x,xs,envelope)-.25+measured(x,z);d=np.maximum(y-target,0)
        # This compression has a strictly positive Y derivative before the
        # return to the untouched inland surface; the return adds positive slope.
        compressed=target+d*(.15+.85*np.exp(-d/4))
        returned=compressed+smooth((d-(12 if revision==52 else 20))/(20 if revision==52 else 40))*(y-compressed)
        weight=smooth((x-98)/18)*smooth((212-x)/24)*(smooth((z+12)/12) if revision==52 else smooth((z-18)/7))*smooth(((36 if revision==50 else 55)-z)/(5 if revision==50 else 10))
        result=v.copy();result[:,1]=y+weight*np.where(y>target,returned-y,0)
        return result

    rows=[];arrays={}
    for original in originals:
        original.name += '_SupportPrevious'
        obj=original.copy();obj.data=original.data.copy();obj.name=original.name.removesuffix('_SupportPrevious')+'_Support';bpy.context.scene.collection.objects.link(obj)
        mesh=obj.data
        bm=bmesh.new();bm.from_mesh(mesh)
        for _ in range(4):
            edges=[e for e in bm.edges if e.calc_length()>.65 and any(95<v.co.x<215 and -350<v.co.y<-230 and (-14 if revision==52 else 16)<v.co.z<(57 if revision==52 else 38) for v in e.verts)]
            if not edges:break
            bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
        bmesh.ops.poke(bm,faces=[f for f in bm.faces if len(f.verts)>3],center_mode='MEAN_WEIGHTED')
        assert all(e.is_manifold or e.is_boundary for e in bm.edges)
        bm.to_mesh(mesh);bm.free();mesh.update()
        before=np.array([v.co[:] for v in mesh.vertices]);after=deform(before)
        normals=np.array([n.vector[:] for n in mesh.corner_normals]);loop_ids=np.array([l.vertex_index for l in mesh.loops])
        # Transform original shading normals by the inverse-transpose Jacobian.
        # Unchanged surfaces retain their original normal direction.
        derivatives=[]
        for axis in range(3):
            offset=np.zeros_like(before);offset[:,axis]=.01
            derivatives.append((deform(before+offset)[:,1]-deform(before-offset)[:,1])/.02)
        dx,dy,dz=derivatives;assert dy.min()>.02,float(dy.min())
        transformed=normals.copy();ny=normals[:,1]/dy[loop_ids]
        transformed[:,0]-=dx[loop_ids]*ny;transformed[:,1]=ny;transformed[:,2]-=dz[loop_ids]*ny
        transformed/=np.linalg.norm(transformed,axis=1)[:,None]
        mesh.vertices.foreach_set('co',after.ravel())
        for attrname in ['custom_normal','sharp_edge']:
            attr=mesh.attributes.get(attrname)
            if attr:mesh.attributes.remove(attr)
        for f in mesh.polygons:f.use_smooth=True
        mesh.update();mesh.normals_split_custom_set(transformed.tolist());mesh.update()
        bm=bmesh.new();bm.from_mesh(mesh);assert all(f.calc_area()>1e-10 for f in bm.faces);bm.free()
        assert np.array_equal(before[:,[0,2]],after[:,[0,2]])
        ceiling=36 if revision==50 else 55
        assert np.array_equal(before[before[:,2]>=ceiling],after[before[:,2]>=ceiling])
        floor=-12 if revision==52 else 18
        assert np.array_equal(before[before[:,2]<=floor],after[before[:,2]<=floor])
        displacement=np.linalg.norm(after-before,axis=1)
        rows.append(dict(previous=original.name,candidate=obj.name,vertices=len(mesh.vertices),triangles=len(mesh.polygons),uv_channels=len(mesh.uv_layers),changed_vertices=int(np.count_nonzero(displacement>1e-7)),max_displacement_m=float(displacement.max()),minimum_sampled_y_derivative=float(dy.min()),preserved_ceiling_m=ceiling,preserved_floor_m=floor,positions_outside_height_band_preserved=True))
        arrays[obj.name+'_before']=before;arrays[obj.name+'_after']=after
    keep={bpy.data.objects[row[key]] for row in rows for key in ['previous','candidate']}
    for obj in list(bpy.data.objects):
        if obj not in keep:bpy.data.objects.remove(obj,do_unlink=True)
    for image in bpy.data.images:
        if image.filepath:image.filepath=bpy.path.abspath(image.filepath)
    OUT.mkdir();np.savez_compressed(OUT/'shape-comparison.npz',xs=xs,envelope=envelope,**arrays)
    result=dict(result='SOURCE_CANDIDATE',sources=source_hashes,meshes=rows,scope='Shared continuous Y deformation adds supporting mass beneath right entrance/plateau ledges. Upper ground at or above36m, all XZ positions and lower faces at or below18m stay fixed. Three separate meshes retain their material/UV provenance. Source join, vegetation contact and native review required; no acceptance.')
    if revision in [51,52]:result.update(scope='Refine rejected50 by carrying the shared deformation through the entire upper cliff/plateau join, fading above45m to unchanged55m. Measured coastal rock relief varies the supporting contour. All XZ and lower faces below18m remain fixed; tree-ground heights and three native meshes must migrate together if selected.',scan_missing_filled=missing)
    if revision==52:result.update(scope='Refine rejected51 with the same continuous column deformation through the cliff foot, including accepted Cave_R35. Underwater fade-12m to0m; upper fade45m to55m. Inland return narrows from20-60m to12-32m behind the measured front contour. Four separate terrain meshes and affected visible tree-ground heights must migrate together; source silhouette and shared-boundary repair/review required.')
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffMass.blend'))
    return result

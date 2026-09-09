"""Blender MCP: preserve native scan LODs and author a separate metric lighting UV."""
from pathlib import Path
import hashlib,importlib.util,json,re
import bpy,numpy as np
from io_scene_fbx import parse_fbx
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/scanned-lighting-v1'
BLEND=OUT/'ScannedLighting.blend'
GATE=ROOT/'gates/lightmap-allocation/scan-source-1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def module(name,file):
    s=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def child(e,n):return next(x for x in e.elems if x.id==n)
def native_rows():
    sources=json.loads((OUT/'source-index.json').read_text())['sources'];inspection=json.loads((ROOT/'gates/mcp/scan-lm-inspect-1/result.json').read_text());rows=[]
    for source in sources:
        file=ROOT/source['file'];assert sha(file)==source['sha256'];tree,_=parse_fbx.parse(str(file));geoms=[g for g in child(tree,b'Objects').elems if g.id==b'Geometry'];assert len(geoms)==4
        for lod,g in enumerate(geoms):
            vertices=np.asarray(child(g,b'Vertices').props[0],dtype=np.float32).reshape(-1,3);raw=np.asarray(child(g,b'PolygonVertexIndex').props[0]).reshape(-1,3);faces=np.where(raw<0,-raw-1,raw)
            assert len(faces)==inspection['meshes'][source['name']]['triangles'][lod]
            uv=child(g,b'LayerElementUV');assert child(uv,b'MappingInformationType').props[0]==b'ByPolygonVertex' and child(uv,b'ReferenceInformationType').props[0]==b'IndexToDirect'
            uv0=np.asarray(child(uv,b'UV').props[0],dtype=np.float32).reshape(-1,2)[np.asarray(child(uv,b'UVIndex').props[0])]
            normal=child(g,b'LayerElementNormal');assert child(normal,b'ReferenceInformationType').props[0]==b'Direct'
            normals=np.asarray(child(normal,b'Normals').props[0],dtype=np.float32).reshape(-1,3)
            name=source['name'].replace('SM_ScannedLagoon_','SM_LM_Scan_')+('_LOD'+str(lod) if lod else '')
            rows.append(dict(name=name,original=source['name'],lod=lod,source=source['file'],source_sha256=source['sha256'],triangles=len(faces),vertices=vertices,faces=faces,uv0=uv0,normals=normals))
    return rows
def main(mode):
    assert mode in ['INSPECT','CREATE','FRESH'] or re.fullmatch(r'(?:APPLY_REPAIR_|AUTHOR_(?:(?:PROXY|UNWRAP)_)?)(?:[0-9]|1[01])',mode)
    h=module('_scan_snapshot','author_pier_lightmap_uv.py')
    if mode=='INSPECT':
        assert not bpy.data.is_dirty and not BLEND.exists();rows=native_rows()
        r=dict(status='INSPECTED',current_path=bpy.data.filepath,current_objects=[o.name for o in bpy.data.objects],native_lods=[{k:v for k,v in x.items() if not isinstance(v,np.ndarray)} for x in rows])
        file=GATE/'source-inspection.json';assert not file.exists();file.write_text(json.dumps(r,indent=2)+'\n');return r
    if mode=='CREATE':
        inspected=json.loads((GATE/'source-inspection.json').read_text());assert not bpy.data.is_dirty and not BLEND.exists() and bpy.data.filepath==inspected['current_path'] and [o.name for o in bpy.data.objects]==inspected['current_objects']
        rows=native_rows();bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True);bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01;records=[]
        for row in rows:
            mesh=bpy.data.meshes.new(row['name']);mesh.from_pydata(row['vertices'].tolist(),[],row['faces'].tolist());mesh.update();obj=bpy.data.objects.new(row['name'],mesh);bpy.context.scene.collection.objects.link(obj)
            mesh.uv_layers.new(name='UV0Material').data.foreach_set('uv',row['uv0'].ravel());mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=np.bool_));mesh.normals_split_custom_set(row['normals'].tolist())
            d=h.snapshot(mesh);assert np.array_equal(d['vertices'],row['vertices']) and np.array_equal(d['loops'].reshape(-1,3),row['faces']) and np.array_equal(d['uv0'],row['uv0'])
            folder=OUT/row['name'];folder.mkdir();np.savez_compressed(folder/'original.npz',**d)
            records.append({k:v for k,v in row.items() if not isinstance(v,np.ndarray)})
        bpy.ops.wm.save_as_mainfile(filepath=str(BLEND));r=dict(status='NATIVE_SOURCE_CREATED',coordinate_units='centimetres; scene scale_length0.01; original native FBX positions retained exactly',rows=records,blend_sha256=sha(BLEND));(OUT/'manifest.json').write_text(json.dumps(r,indent=2)+'\n');return dict(status=r['status'],lods=len(records))
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==BLEND.resolve();manifest=json.loads((OUT/'manifest.json').read_text());assert sha(BLEND)==manifest['blend_sha256']
    if mode=='FRESH':
        bpy.ops.wm.open_mainfile(filepath=str(BLEND),use_scripts=False,load_ui=False)
        for row in manifest['rows']:
            folder=OUT/row['name'];original=dict(np.load(folder/'original.npz'));mesh=bpy.data.objects[row['name']].data;got=h.snapshot(mesh);assert all(np.array_equal(v,got[k]) for k,v in original.items())
            if row.get('lighting_file'):
                d=np.load(folder/row['lighting_file']);assert np.array_equal(h.array(mesh.uv_layers[1].data,'uv',2),d['uv1']) and np.array_equal(h.array(mesh.uv_layers[2].data,'uv',2),d['uv2'])
        return dict(status='FRESH_SOURCE_PASS',lods=len(manifest['rows']),dirty=bpy.data.is_dirty)
    if mode.startswith('APPLY_REPAIR_'):
        row=manifest['rows'][int(mode.split('_')[-1])];folder=OUT/row['name'];plan_dir=ROOT/'gates/lightmap-allocation/scan-layout-repair-1'/row['name'];plan=json.loads((plan_dir/'plan.json').read_text());assert plan['status']=='CALCULATED_LAYOUT_NOT_AUTHORED' and sha(ROOT/plan['source'])==plan['source_sha256']
        assert json.loads((plan_dir/'padding.json').read_text())['status']=='PASS' and not (folder/'lighting-repaired.npz').exists()
        original=dict(np.load(folder/'original.npz'));layout=dict(np.load(plan_dir/'layout.npz'));assert np.array_equal(layout['loops'],original['loops']);mesh=bpy.data.objects[row['name']].data;assert len(mesh.uv_layers)==3 and all(np.array_equal(v,h.snapshot(mesh)[k]) for k,v in original.items())
        uv=layout['uv1'];guard=np.ldexp(uv,24);mesh.uv_layers[1].data.foreach_set('uv',uv.ravel());mesh.uv_layers[2].data.foreach_set('uv',guard.ravel());assert all(np.array_equal(v,h.snapshot(mesh)[k]) for k,v in original.items())
        np.savez_compressed(folder/'lighting-repaired.npz',**original,uv1=uv,uv2=guard);row.update(lighting_file='lighting-repaired.npz',repair_plan=str((plan_dir/'plan.json').relative_to(ROOT)),verified_layout_resolution=plan['effective_resolution'],minimum_layout_density=plan['minimum_density'])
        bpy.ops.wm.save_as_mainfile(filepath=str(BLEND));manifest['blend_sha256']=sha(BLEND);(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');return dict(status='VERIFIED_REPAIR_APPLIED',name=row['name'],resolution=plan['effective_resolution'],minimum_density=plan['minimum_density'])
    unwrap_mode='_UNWRAP_' in mode;proxy_mode=unwrap_mode or '_PROXY_' in mode;index=int(mode.split('_')[-1]);row=manifest['rows'][index];folder=OUT/row['name'];suffix='-unwrap' if unwrap_mode else '-proxy' if proxy_mode else '';lighting_file='lighting'+suffix+'.npz';report_file='author'+suffix+'.json';assert not (folder/lighting_file).exists();obj=bpy.data.objects[row['name']];mesh=obj.data;original=dict(np.load(folder/'original.npz'));assert all(np.array_equal(v,h.snapshot(mesh)[k]) for k,v in original.items())
    if len(mesh.uv_layers)>1:
        assert proxy_mode and index==3 and (folder/'lighting.npz').exists(),'Only supersede the retained unwelded LOD3 layout'
        while len(mesh.uv_layers)>1:mesh.uv_layers.remove(mesh.uv_layers[-1])
    assert len(mesh.uv_layers)==1
    mesh.uv_layers.new(name='UV1Lighting',do_init=False);mesh.uv_layers.active_index=1;bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
    proxy=None
    if proxy_mode:
        # Render vertices split at material-UV and normal seams. Weld identical
        # positions only in a temporary lighting proxy, retaining every triangle
        # and its corner order. Production vertices/UV0/basis are never welded.
        vertices,inverse=np.unique(original['vertices'],axis=0,return_inverse=True);faces=inverse[original['loops'].reshape(-1,3)]
        pm=bpy.data.meshes.new('_LightingProxy');pm.from_pydata(vertices.tolist(),[],faces.tolist());pm.update();pm.uv_layers.new(name='UVLighting');proxy=bpy.data.objects.new('_LightingProxy',pm);bpy.context.scene.collection.objects.link(proxy);obj.select_set(False);proxy.select_set(True);bpy.context.view_layer.objects.active=proxy
        assert np.array_equal(vertices[faces],original['vertices'][original['loops'].reshape(-1,3)])
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT')
    if unwrap_mode:assert bpy.ops.uv.unwrap(method='ANGLE_BASED',fill_holes=True,correct_aspect=True,margin=0)=={'FINISHED'}
    else:assert bpy.ops.uv.smart_project(angle_limit=np.deg2rad(35),island_margin=0,area_weight=0,correct_aspect=True,scale_to_bounds=False)=={'FINISHED'}
    bpy.ops.object.mode_set(mode='OBJECT')
    if proxy_mode:
        mesh.uv_layers[1].data.foreach_set('uv',h.array(proxy.data.uv_layers[0].data,'uv',2).ravel());lighting_loops=h.array(proxy.data.loops,'vertex_index',1,np.int32);lighting_vertices=h.array(proxy.data.vertices,'co',3);pm=proxy.data;bpy.data.objects.remove(proxy,do_unlink=True);bpy.data.meshes.remove(pm)
    else:lighting_loops=original['loops'];lighting_vertices=original['vertices']
    mesh.uv_layers.active_index=0;mesh.uv_layers[0].active_render=True
    assert all(np.array_equal(v,h.snapshot(mesh)[k]) for k,v in original.items())
    uv=h.array(mesh.uv_layers[1].data,'uv',2);packer=module('_scan_packer','pack_pier_lightmap_charts.py');metric=dict(original,vertices=lighting_vertices.astype(float)/100,loops=lighting_loops,uv1=uv);items=packer.charts(metric);points=metric['vertices'][lighting_loops.reshape(-1,3)]
    for chart in items:
        q=chart['uv'];p=points[chart['faces']];a,b=q[:,1]-q[:,0],q[:,2]-q[:,0];ua=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]);wa=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
        assert np.all(ua>0) and np.all(wa>0),'Noncollapsed lighting projection';factor=np.sqrt(ua/wa).min();chart['uv']/=factor;chart['size']/=factor
    resolution=4096//2**row['lod'];lo=0.;hi=float(resolution)
    for _ in range(25):
        mid=(lo+hi)/2
        if packer.pack(items,resolution,mid) is None:hi=mid
        else:lo=mid
    density=lo*.995;placements=packer.pack(items,resolution,density);assert placements is not None;packed=np.empty((len(points),3,2),np.float32)
    for chart in items:packed[chart['faces']]=(chart['uv']*density+placements[chart['index']])/resolution
    mesh.uv_layers[1].data.foreach_set('uv',packed.ravel());guard=np.ldexp(packed,24);mesh.uv_layers.new(name='UV2WeldGuard').data.foreach_set('uv',guard.ravel());assert all(np.array_equal(v,h.snapshot(mesh)[k]) for k,v in original.items())
    np.savez_compressed(folder/lighting_file,**original,uv1=packed.reshape(-1,2),uv2=guard.reshape(-1,2),lighting_loops=lighting_loops);report=dict(status='AUTHORED_REQUIRES_LAYOUT_EXPORT_NATIVE_REVIEW',name=row['name'],lod=row['lod'],triangles=row['triangles'],charts=len(items),lighting_proxy=proxy_mode,provisional_base_resolution=4096,effective_resolution=resolution,minimum_density=density,padding_pixels=4,allocation_accepted=False)
    report['method']='ANGLE_BASED' if unwrap_mode else 'SMART_PROJECT';(folder/report_file).write_text(json.dumps(report,indent=2)+'\n');row['lighting_file']=lighting_file;row['author_file']=report_file;bpy.ops.wm.save_as_mainfile(filepath=str(BLEND));manifest['blend_sha256']=sha(BLEND);(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');return report

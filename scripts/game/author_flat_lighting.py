"""Blender MCP lighting-channel preparation for seven flat surfaces and eight supports."""
from pathlib import Path
import hashlib,importlib.util,json
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
PLAN=ROOT/'gates/lightmap-allocation/flat-four-lod-layout-1'
SUPPORT_PLAN=ROOT/'gates/lightmap-allocation/support-64-layout-1'
OUT=ROOT/'artifacts/environment/flat-lighting-v1'
SOURCES={
    'nav':('artifacts/navigation/island-nav-900x30-runtime-v1/Island_Navigable_Runtime.blend','2aabed0fb74245bd38cca73bbb3821cd17098b7b9e6f2938d9d299b79124de56'),
    'plateau':('artifacts/environment/lagoon-reshape-v1/LagoonReshape.blend','ce5d3d8bb1fade00d722bfd34b61cc5261be2aaea8084495796ee2fdf3f0423a'),
}


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def module(name,file):
    s=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m


def inventory(group):
    assert group in SOURCES
    source=ROOT/SOURCES[group][0];assert sha(source)==SOURCES[group][1]
    layout=json.loads((PLAN/'layout-prediction.json').read_text());assert all(r['passes_layout'] for r in layout['lods'])
    support={r['name']:r for r in json.loads((SUPPORT_PLAN/'result.json').read_text())['meshes']};rows=[]
    for r in json.loads((PLAN/'result.json').read_text())['lods']:
        if r['status']!='CALCULATED_LAYOUT_NOT_AUTHORED':continue
        name=r['name'];is_plateau=name.startswith('SM_NAV_Plateau_')
        if is_plateau!=(group=='plateau'):continue
        original=ROOT/r['source'];assert sha(original)==r['source_sha256']
        lod=r['lod'];small=name in support
        if small:assert lod==0 and support[name]['lods']==1 and support[name]['source_sha256']==r['source_sha256']
        plan=(SUPPORT_PLAN/(name+'.npz')) if small else PLAN/(name+'_LOD'+str(lod)+'.npz')
        object_name=name+('_LOD'+str(lod) if lod else '')
        candidate=name.replace('SM_NAV_','SM_LM_Flat_',1)+('_LOD'+str(lod) if lod else '')
        rows.append(dict(original_name=name,object_name=object_name,name=candidate,lod=lod,triangles=r['triangles'],resolution=64 if small else r['resolution'],source=str(original.relative_to(ROOT)),source_sha256=r['source_sha256'],plan=str(plan.relative_to(ROOT)),plan_sha256=sha(plan)))
    assert len(rows)==(24 if group=='nav' else 12)
    return source,rows


def main(group,mode):
    import bpy
    assert mode in ['inspect','author','fresh','export']
    source,rows=inventory(group);folder=OUT/group;blend=folder/'FlatLighting.blend';h=module('_flat_snapshot','author_cliff_lightmap_uv.py')
    assert not bpy.data.is_dirty
    if mode=='inspect':
        assert not (PLAN/(group+'-blender-inspection.json')).exists(),'Preserve previous inspection'
        bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
        for r in rows:
            o=bpy.data.objects[r['object_name']];m=o.data
            assert not o.modifiers and len(m.uv_layers)==2 and len(m.polygons)==r['triangles'] and all(len(p.vertices)==3 for p in m.polygons)
        proof=dict(status='INSPECTED',group=group,source_sha256=sha(source),objects=len(bpy.data.objects),rows=rows)
        (PLAN/(group+'-blender-inspection.json')).write_text(json.dumps(proof,indent=2)+'\n');return dict(status='INSPECTED',objects=proof['objects'],meshes=len(rows))
    if mode=='author':
        assert not folder.exists() and Path(bpy.data.filepath).resolve()==source.resolve()
        proof=json.loads((PLAN/(group+'-blender-inspection.json')).read_text());assert proof['rows']==rows and proof['source_sha256']==sha(source)
        folder.mkdir(parents=True);records=[]
        for r in rows:
            original=bpy.data.objects[r['object_name']];m=original.data;d=h.snapshot(m);faces=d['loops'].reshape(-1,3);used,inverse=np.unique(faces,return_inverse=True)
            uv=dict(np.load(ROOT/r['plan']))['uv2'];assert uv.size==len(faces)*6
            new=bpy.data.meshes.new(r['name']);new.from_pydata(d['vertices'][used].tolist(),[],inverse.reshape(-1,3).tolist());new.update()
            obj=original.copy();obj.name=r['name'];obj.data=new;bpy.context.scene.collection.objects.link(obj)
            for material in m.materials:new.materials.append(material)
            for i,p in enumerate(m.polygons):new.polygons[i].material_index=p.material_index;new.polygons[i].use_smooth=p.use_smooth
            for channel,layer in enumerate(m.uv_layers):new.uv_layers.new(name=layer.name).data.foreach_set('uv',d['uv'+str(channel)].ravel())
            for channel,values in [(2,uv),(3,np.ldexp(uv,24))]:new.uv_layers.new(name='UV2Lighting' if channel==2 else 'UV3WeldGuard').data.foreach_set('uv',values.ravel())
            for layer in m.color_attributes:
                assert layer.domain=='POINT' and layer.data_type=='FLOAT_COLOR'
                new.color_attributes.new(name=layer.name,type='FLOAT_COLOR',domain='POINT').data.foreach_set('color',h.array(layer.data,'color',4)[used].ravel())
            new.normals_split_custom_set(d['normals'].tolist());new.uv_layers.active_index=0;new.uv_layers[0].active_render=True
            got=h.snapshot(new);assert np.array_equal(got['vertices'][got['loops'].ravel()],d['vertices'][d['loops'].ravel()])
            assert all(np.array_equal(got[k],d[k]) for k in ['uv0','uv1','materials'])
            got.update(uv2=h.array(new.uv_layers[2].data,'uv',2),uv3=h.array(new.uv_layers[3].data,'uv',2),original_faces=np.arange(len(faces)),original_normal_input=d['normals'])
            sub=folder/r['name'];sub.mkdir();npz=sub/(r['name']+'.npz');np.savez_compressed(npz,**got)
            unchanged=h.snapshot(m);assert all(np.array_equal(v,unchanged[k]) for k,v in d.items())
            original.hide_render=True;obj.hide_render=False;obj.hide_set(False)
            records.append(dict(**r,npz_sha256=sha(npz),metrics=h.metrics(new,got['uv2'])))
        bpy.ops.wm.save_as_mainfile(filepath=str(blend))
        result=dict(status='AUTHORED_REQUIRES_SOURCE_EXPORT_NATIVE_REVIEW',group=group,source_sha256=sha(source),candidate_sha256=sha(blend),original_objects=proof['objects'],rows=records,bake_attempted=False,production_changed=False)
        (folder/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');return dict(status=result['status'],meshes=len(records))
    proof=json.loads((folder/'manifest.json').read_text());assert sha(blend)==proof['candidate_sha256']
    if mode=='fresh':
        bpy.ops.wm.open_mainfile(filepath=str(blend),use_scripts=False,load_ui=False)
        for r in rows:
            m=bpy.data.objects[r['name']].data;d=dict(np.load(folder/r['name']/(r['name']+'.npz')));got=h.snapshot(m)
            got.update(uv2=h.array(m.uv_layers[2].data,'uv',2),uv3=h.array(m.uv_layers[3].data,'uv',2));assert all(np.array_equal(v,d[k]) for k,v in got.items())
        assert len(bpy.data.objects)==proof['original_objects']+len(rows)
        return dict(status='FRESH_SOURCE_PASS',meshes=len(rows),dirty=bpy.data.is_dirty)
    assert Path(bpy.data.filepath).resolve()==blend.resolve()
    exporter=module('_flat_export','export_cliff01_lighting.py')
    for r in rows:exporter.main(folder/r['name'],ROOT/r['source'],blend)
    return dict(status='EXPORTED_REQUIRES_INDEPENDENT_READBACK',meshes=len(rows))

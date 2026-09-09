"""Blender MCP authoring of the measured, source-identical Cliff01 partition."""
from pathlib import Path
import bpy, hashlib, importlib.util, json
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
PLAN=ROOT/'gates/lightmap-allocation/cliff01-partition-1'
OUT=ROOT/'artifacts/environment/cliff01-lighting-v1'
SOURCE=ROOT/'artifacts/environment/lagoon-reshape-v1/LagoonReshape.blend'
NAME='SM_NAV_InteriorCliff_01'
BLEND_NAME='Cliff01Lighting.blend'


def helper():
    spec=importlib.util.spec_from_file_location('_cliff01_snapshot',ROOT/'scripts/game/author_cliff_lightmap_uv.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


def inspect():
    assert not bpy.data.is_dirty
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
    obj=bpy.data.objects[NAME];m=obj.data
    plan=json.loads((PLAN/'plan.json').read_text())
    assert not obj.modifiers and len(m.polygons)==plan['original_triangles'] and len(m.uv_layers)==2
    result=dict(source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),name=NAME,triangles=len(m.polygons),uv_layers=[x.name for x in m.uv_layers],color_layers=[dict(name=x.name,domain=x.domain,type=x.data_type) for x in m.color_attributes],transform=[list(row) for row in obj.matrix_world],objects=len(bpy.data.objects))
    (PLAN/'blender-inspection.json').write_text(json.dumps(result,indent=2)+'\n');return result


def author():
    assert not OUT.exists() and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==SOURCE.resolve()
    inspection=json.loads((PLAN/'blender-inspection.json').read_text())
    assert inspection['source_sha256']==hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    plan=json.loads((PLAN/'plan.json').read_text());h=helper();original=bpy.data.objects[NAME];m=original.data;d=h.snapshot(m)
    faces=d['loops'].reshape(-1,3);assert len(faces)==plan['original_triangles']
    OUT.mkdir();rows=[]
    for row in plan['sectors']:
        selection=dict(np.load(PLAN/(row['name']+'.npz')));ids=selection['original_faces'];used,inverse=np.unique(faces[ids],return_inverse=True)
        new=bpy.data.meshes.new(row['name']);new.from_pydata(d['vertices'][used].tolist(),[],inverse.reshape(-1,3).tolist());new.update()
        obj=original.copy();obj.name=row['name'];obj.data=new;bpy.context.scene.collection.objects.link(obj)
        for mat in m.materials:new.materials.append(mat)
        corners=(ids[:,None]*3+np.arange(3)).ravel()
        for i,old in enumerate(ids):new.polygons[i].material_index=m.polygons[int(old)].material_index;new.polygons[i].use_smooth=m.polygons[int(old)].use_smooth
        for channel,layer in enumerate(m.uv_layers):
            added=new.uv_layers.new(name=layer.name);added.data.foreach_set('uv',d['uv'+str(channel)][corners].ravel())
        for channel,values in [(2,selection['uv2']),(3,np.ldexp(selection['uv2'],24))]:
            added=new.uv_layers.new(name='UV2Lighting' if channel==2 else 'UV3WeldGuard');added.data.foreach_set('uv',values.ravel())
        for layer in m.color_attributes:
            assert layer.domain=='POINT' and layer.data_type=='FLOAT_COLOR'
            colors=h.array(layer.data,'color',4);added=new.color_attributes.new(name=layer.name,type='FLOAT_COLOR',domain='POINT');added.data.foreach_set('color',colors[used].ravel())
        new.normals_split_custom_set(d['normals'][corners].tolist());new.uv_layers.active_index=0;new.uv_layers[0].active_render=True
        actual=h.snapshot(new)
        assert np.array_equal(actual['vertices'][actual['loops'].ravel()],d['vertices'][faces[ids].ravel()])
        assert all(np.array_equal(actual[k],d[k][corners]) for k in ['uv0','uv1'])
        actual.update(uv2=h.array(new.uv_layers[2].data,'uv',2),uv3=h.array(new.uv_layers[3].data,'uv',2),original_faces=ids,original_normal_input=d['normals'][corners])
        np.savez_compressed(OUT/(row['name']+'.npz'),**actual)
        metrics=h.metrics(new,actual['uv2']);assert metrics['minimum_density_at_2048']*.5>=4
        rows.append(dict(**row,metrics=metrics,npz_sha256=hashlib.sha256((OUT/(row['name']+'.npz')).read_bytes()).hexdigest()))
        obj.hide_render=False;obj.hide_set(False)
    original.hide_render=True
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/BLEND_NAME))
    result=dict(status='AUTHORED_REQUIRES_EXPORT_NATIVE_REVIEW',source_sha256=inspection['source_sha256'],candidate_sha256=hashlib.sha256((OUT/BLEND_NAME).read_bytes()).hexdigest(),sectors=rows,original_objects=inspection['objects'],metric_isolated_faces=plan.get('metric_isolated_faces',[]),bake_attempted=False,production_changed=False)
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');return result


def fresh():
    assert not bpy.data.is_dirty
    proof=json.loads((OUT/'manifest.json').read_text())
    assert hashlib.sha256((OUT/BLEND_NAME).read_bytes()).hexdigest()==proof['candidate_sha256']
    bpy.ops.wm.open_mainfile(filepath=str(OUT/BLEND_NAME),use_scripts=False,load_ui=False);h=helper()
    for row in proof['sectors']:
        m=bpy.data.objects[row['name']].data;d=dict(np.load(OUT/(row['name']+'.npz')));got=h.snapshot(m)
        got.update(uv2=h.array(m.uv_layers[2].data,'uv',2),uv3=h.array(m.uv_layers[3].data,'uv',2))
        assert all(np.array_equal(v,d[k]) for k,v in got.items()),row['name']
    assert len(bpy.data.objects)==proof['original_objects']+len(proof['sectors'])
    return dict(status='FRESH_SOURCE_PASS',sectors=len(proof['sectors']),dirty=bpy.data.is_dirty)

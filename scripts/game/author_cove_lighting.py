"""Blender MCP authoring for five inspected adjacent cave/inner-cove surfaces."""
from pathlib import Path
import bpy,hashlib,importlib.util,json
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/lagoon-reshape-v1/LagoonReshape.blend'
PLAN=ROOT/'gates/lightmap-allocation/remaining-cliff-partitions-1'
OUT=ROOT/'artifacts/environment/cove-lighting-v1'
BLEND_NAME='CoveLighting.blend'
INSPECTION_FILE='cove-source-inspection.json'
NAMES=['SM_NAV_Cave_L','SM_NAV_Cave_R','SM_NAV_InteriorCliff_02_B','SM_NAV_InteriorCliff_03','SM_NAV_InteriorCliff_04']


def module(name,file):
    s=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m


def inspect():
    assert not bpy.data.is_dirty
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False);rows=[]
    for name in NAMES:
        o=bpy.data.objects[name];p=json.loads((PLAN/name/'plan.json').read_text());assert not o.modifiers and len(o.data.uv_layers)==2 and len(o.data.polygons)==p['original_triangles']
        rows.append(dict(name=name,triangles=len(o.data.polygons),uvs=[v.name for v in o.data.uv_layers],colors=[dict(name=c.name,domain=c.domain,type=c.data_type) for c in o.data.color_attributes],transform=[list(r) for r in o.matrix_world],source_fbx_sha256=p['source_sha256']))
    result=dict(source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),objects=len(bpy.data.objects),meshes=rows);(PLAN/INSPECTION_FILE).write_text(json.dumps(result,indent=2)+'\n');return result


def author():
    assert not OUT.exists() and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==SOURCE.resolve()
    inspected=json.loads((PLAN/INSPECTION_FILE).read_text());assert inspected['source_sha256']==hashlib.sha256(SOURCE.read_bytes()).hexdigest();h=module('_cove_snapshot','author_cliff_lightmap_uv.py');OUT.mkdir(parents=True);groups=[]
    for name in NAMES:
        p=json.loads((PLAN/name/'plan.json').read_text());original=bpy.data.objects[name];m=original.data;d=h.snapshot(m);faces=d['loops'].reshape(-1,3);folder=OUT/name;folder.mkdir();rows=[]
        for row in p['sectors']:
            selection=dict(np.load(PLAN/name/(row['name']+'.npz')));ids=selection['original_faces'];used,inverse=np.unique(faces[ids],return_inverse=True);corners=(ids[:,None]*3+np.arange(3)).ravel()
            new=bpy.data.meshes.new(row['name']);new.from_pydata(d['vertices'][used].tolist(),[],inverse.reshape(-1,3).tolist());new.update();obj=original.copy();obj.name=row['name'];obj.data=new;bpy.context.scene.collection.objects.link(obj)
            for material in m.materials:new.materials.append(material)
            for i,old in enumerate(ids):new.polygons[i].material_index=m.polygons[int(old)].material_index;new.polygons[i].use_smooth=m.polygons[int(old)].use_smooth
            for channel,layer in enumerate(m.uv_layers):new.uv_layers.new(name=layer.name).data.foreach_set('uv',d['uv'+str(channel)][corners].ravel())
            for channel,values in [(2,selection['uv2']),(3,np.ldexp(selection['uv2'],24))]:new.uv_layers.new(name='UV2Lighting' if channel==2 else 'UV3WeldGuard').data.foreach_set('uv',values.ravel())
            for layer in m.color_attributes:
                assert layer.domain=='POINT' and layer.data_type=='FLOAT_COLOR';colors=h.array(layer.data,'color',4);new.color_attributes.new(name=layer.name,type='FLOAT_COLOR',domain='POINT').data.foreach_set('color',colors[used].ravel())
            new.normals_split_custom_set(d['normals'][corners].tolist());new.uv_layers.active_index=0;new.uv_layers[0].active_render=True
            actual=h.snapshot(new);assert np.array_equal(actual['vertices'][actual['loops'].ravel()],d['vertices'][faces[ids].ravel()]);assert all(np.array_equal(actual[k],d[k][corners]) for k in ['uv0','uv1'])
            actual.update(uv2=h.array(new.uv_layers[2].data,'uv',2),uv3=h.array(new.uv_layers[3].data,'uv',2),original_faces=ids,original_normal_input=d['normals'][corners]);file=folder/(row['name']+'.npz');np.savez_compressed(file,**actual);metrics=h.metrics(new,actual['uv2']);assert metrics['minimum_density_at_2048']*.5>=4
            rows.append(dict(**row,metrics=metrics,npz_sha256=hashlib.sha256(file.read_bytes()).hexdigest()));obj.hide_render=False;obj.hide_set(False)
        unchanged=h.snapshot(m);assert all(np.array_equal(v,unchanged[k]) for k,v in d.items());original.hide_render=True
        group=dict(name=name,original_triangles=len(faces),sectors=rows,source_fbx_sha256=p['source_sha256'],source_fbx=p['source']);(folder/'manifest.json').write_text(json.dumps(group,indent=2)+'\n');groups.append(group)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/BLEND_NAME))
    result=dict(status='AUTHORED_REQUIRES_LAYOUT_EXPORT_NATIVE_COST',source_sha256=inspected['source_sha256'],candidate_sha256=hashlib.sha256((OUT/BLEND_NAME).read_bytes()).hexdigest(),original_objects=inspected['objects'],groups=groups,production_changed=False,bake_attempted=False)
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');return dict(status=result['status'],meshes=len(groups),sectors=sum(len(g['sectors']) for g in groups),triangles=sum(g['original_triangles'] for g in groups))


def fresh():
    assert not bpy.data.is_dirty;proof=json.loads((OUT/'manifest.json').read_text());assert hashlib.sha256((OUT/BLEND_NAME).read_bytes()).hexdigest()==proof['candidate_sha256']
    bpy.ops.wm.open_mainfile(filepath=str(OUT/BLEND_NAME),use_scripts=False,load_ui=False);h=module('_cove_fresh','author_cliff_lightmap_uv.py');count=0
    for g in proof['groups']:
        for row in g['sectors']:
            m=bpy.data.objects[row['name']].data;d=dict(np.load(OUT/g['name']/(row['name']+'.npz')));got=h.snapshot(m);got.update(uv2=h.array(m.uv_layers[2].data,'uv',2),uv3=h.array(m.uv_layers[3].data,'uv',2));assert all(np.array_equal(v,d[k]) for k,v in got.items()),row['name'];count+=1
    assert len(bpy.data.objects)==proof['original_objects']+count;return dict(status='FRESH_SOURCE_PASS',sectors=count,dirty=bpy.data.is_dirty)


def export():
    helper=module('_cove_export','export_cliff01_lighting.py');results=[]
    for name in NAMES:
        plan=json.loads((PLAN/name/'plan.json').read_text());original=ROOT/plan['source'];assert hashlib.sha256(original.read_bytes()).hexdigest()==plan['source_sha256']
        results.append(helper.main(OUT/name,original,OUT/BLEND_NAME))
    return dict(status='EXPORTED_REQUIRES_INDEPENDENT_READBACK',groups=len(results),sectors=sum(len(r['sectors']) for r in results))

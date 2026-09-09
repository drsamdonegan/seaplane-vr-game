"""Blender MCP: retain the verified UV1 layout across UE's vertex welding."""
from pathlib import Path
import hashlib,importlib.util,json,shutil
import bpy,numpy as np
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/shore-rock-lightmaps-v3'
OUT=ROOT/'artifacts/environment/shore-rock-lightmaps-v4'
SCALE=2**24
def snapshot(mesh):
    s=importlib.util.spec_from_file_location('_rock_guard_snapshot',ROOT/'scripts/game/author_pier_lightmap_uv.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);result=m.snapshot(mesh)
    for index in range(1,len(mesh.uv_layers)):result['uv'+str(index)]=m.array(mesh.uv_layers[index].data,'uv',2)
    return result
def main():
    assert not bpy.data.is_dirty and not OUT.exists()
    profile=json.loads((ROOT/'scripts/game/shore_rock_lightmaps.json').read_text(encoding='utf-8'));OUT.mkdir();rows=[]
    for base,rule in profile['assets'].items():
        file=SOURCE/(base+'.blend');assert hashlib.sha256(file.read_bytes()).hexdigest()==profile['candidate_source_sha256'][base]
        bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False,load_ui=False)
        expected={base+('_LOD'+str(i) if i else '') for i in range(4)};assert {o.name for o in bpy.data.objects}==expected
        for name in sorted(expected):
            mesh=bpy.data.objects[name].data;assert len(mesh.uv_layers)==2
            original=snapshot(mesh);d=dict(np.load(SOURCE/(name+'.npz')))
            for k,v in original.items():assert np.array_equal(v,d[k]),(name,k)
            guard=np.ldexp(d['uv1'],24);assert np.isfinite(guard).all()
            # All distinct float32 source coordinates must remain farther apart
            # than the engine's fixed 1/1024 UV welding tolerance.
            for axis in range(2):
                unique=np.unique(guard[:,axis]);assert np.diff(unique).min()>1/1024
            layer=mesh.uv_layers.new(name='UV2LightmapWeldGuard',do_init=False);layer.data.foreach_set('uv',guard.ravel());mesh.uv_layers.active_index=0
            d['uv2']=guard;np.savez_compressed(OUT/(name+'.npz'),**d)
            after=snapshot(mesh);assert all(np.array_equal(after[k],v) for k,v in original.items())
            rows.append(dict(name=name,triangles=len(mesh.polygons),uv0_uv1_geometry_basis_materials_preserved=True,guard_scale=SCALE,guard_coordinate_separation_gt_engine_threshold=True))
        target=OUT/(base+'.blend');bpy.ops.wm.save_as_mainfile(filepath=str(target));assert not bpy.data.is_dirty
    shutil.copy2(SOURCE/'layout-verification.json',OUT/'layout-verification.json')
    # Layout verification is inherited only because every UV1 value and every
    # source geometric field was compared exactly above. UV2 is unused by shading.
    result=dict(status='SOURCE_GUARD_AUTHORED',lods=rows,source_sha256={b:hashlib.sha256((OUT/(b+'.blend')).read_bytes()).hexdigest() for b in profile['assets']},lightmap_channel=1,unused_guard_channel=2,layout_unchanged_from_v3=True)
    (OUT/'guard-source.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');return result
def fresh():
    assert not bpy.data.is_dirty
    proof=json.loads((OUT/'guard-source.json').read_text(encoding='utf-8'))
    for base,pin in proof['source_sha256'].items():
        file=OUT/(base+'.blend');assert hashlib.sha256(file.read_bytes()).hexdigest()==pin
        bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and len(bpy.data.objects)==4
        for obj in bpy.data.objects:
            d=dict(np.load(OUT/(obj.name+'.npz')));actual=snapshot(obj.data)
            assert set(actual)==set(d) and all(np.array_equal(actual[k],d[k]) for k in d),obj.name
    return dict(status='FRESH_SOURCE_GUARD_PASS',sources=proof['source_sha256'],dirty=bpy.data.is_dirty)

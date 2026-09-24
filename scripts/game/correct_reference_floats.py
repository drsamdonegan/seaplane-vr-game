"""Blender MCP correction of the pre-release float step, preserving baked UVs."""
from pathlib import Path
import bpy,json,hashlib

ROOT=Path(__file__).resolve().parents[2]
P=json.loads((ROOT/'scripts/game/reference_aircraft.json').read_text())
OUT=ROOT/P['output']

def main():
    source=OUT/'ReferenceFloatplane-finished.blend'
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve()
    manifest=json.loads((OUT/'manifest.json').read_text())
    assert hashlib.sha256(source.read_bytes()).hexdigest()==manifest['source_sha256']
    assert P['float_stations'][4][3]>P['float_stations'][5][3], 'Aft bottom must rise behind the step'
    old=[-92,-99,-112,-126,-135,-126,-133,-124,-105,-89,-83]
    buoy=json.loads((OUT/'buoyancy.json').read_text());report=[]
    for row in buoy:
        ob=bpy.data.objects['SM_Reference_'+row['part']]
        assert len(ob.data.vertices)==len(row['vertices_cm'])==110
        before_uv=[tuple(u.uv) for u in ob.data.uv_layers.active.data]
        for i,v in enumerate(ob.data.vertices):
            x,w,top,keel=P['float_stations'][i//10]
            assert abs(v.co.x-x)<.001
            if v.co.z<top:v.co.z=top+(v.co.z-top)*(keel-top)/(old[i//10]-top)
        ob.data.update();ob.data.calc_loop_triangles()
        row['vertices_cm']=[list(v.co) for v in ob.data.vertices]
        row['triangles']=[list(t.vertices) for t in ob.data.loop_triangles]
        assert [tuple(u.uv) for u in ob.data.uv_layers.active.data]==before_uv
        report.append(dict(part=row['part'],vertices=len(ob.data.vertices),uv_preserved=True))
    (OUT/'buoyancy.json').write_text(json.dumps(buoy,indent=2)+'\n')
    # The joined source proxy owns the same UV atlas. Update only vertices whose
    # faces have a float material, using its world frame rather than object order.
    proxy=bpy.data.objects['ReferenceBakeProxy'];ids=set()
    for face in proxy.data.polygons:
        if proxy.data.materials[face.material_index].name.startswith(('FloatL_','FloatR_')):ids.update(face.vertices)
    inverse=proxy.matrix_world.inverted()
    for i in ids:
        v=proxy.data.vertices[i];world=proxy.matrix_world@v.co
        matches=[j for j,r in enumerate(P['float_stations']) if abs(r[0]-world.x)<.001]
        assert len(matches)==1;j=matches[0];top=P['float_stations'][j][2];keel=P['float_stations'][j][3]
        if world.z<top:world.z=top+(world.z-top)*(keel-top)/(old[j]-top)
        v.co=inverse@world
    proxy.data.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(source))
    return dict(result='STEP_CORRECTED',parts=report)

def prepare_rebake():
    import importlib.util
    spec=importlib.util.spec_from_file_location('_reference_finish',ROOT/'scripts/game/finish_reference_aircraft.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
    assert not bpy.data.is_dirty
    for name in json.loads((OUT/'uv.json').read_text())['materials']:
        part,role=name.rsplit('_',1);f.graph(bpy.data.materials[name],part,role)
    # Reuse exact runtime names so the finishing/export pipeline remains portable.
    for kind in ['Base','ORM','Normal']:
        image=bpy.data.images.get('T_Reference_'+kind)
        if image:bpy.data.images.remove(image)
    old=bpy.data.materials.get('ReferenceSurface')
    if old:old.name='ReferenceSurface_PreWear'
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'ReferenceFloatplane-wear-source.blend'))
    return dict(result='WEAR_READY')

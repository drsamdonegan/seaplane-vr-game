"""Blender MCP revision: straight forebody, level nose, retained prop/water clearance.

Deform the inspected finished source without repacking its UVs or repainting it.
The unchanged float shape is lowered with its fittings; supports meet the same
fuselage anchors. Runtime mass/contacts are derived again from this source.
"""
from pathlib import Path
import hashlib, importlib.util, json
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/aircraft/reference-v1'
EVIDENCE=ROOT/'gates/reference-straight-nose'
P=json.loads((ROOT/'scripts/game/reference_aircraft.json').read_text())
OLD=json.loads((ROOT/'docs/audits/2026-09-09-straight-nose/before-config.json').read_text())
spec=importlib.util.spec_from_file_location('_straight_nose_author',ROOT/'scripts/game/author_reference_aircraft.py')
A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)

def write(name,value):
    EVIDENCE.mkdir(parents=True,exist_ok=True)
    (EVIDENCE/name).write_text(json.dumps(value,indent=2)+'\n')

def inspect():
    assert not bpy.data.is_dirty
    source=OUT/'ReferenceFloatplane-finished.blend'
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    manifest=json.loads((OUT/'manifest.json').read_text())
    assert hashlib.sha256(source.read_bytes()).hexdigest()==manifest['source_sha256']
    rows=[]
    for obj in bpy.context.scene.objects:
        if 'reference_part' in obj:
            rows.append(dict(part=obj['reference_part'],location=list(obj.location),vertices=len(obj.data.vertices)))
    report=dict(source=str(source),dirty=bpy.data.is_dirty,parts=rows,
                old_hull_stations=OLD['hull_stations'],new_hull_stations=P['hull_stations'],
                old_prop=OLD['propeller_centre'],new_prop=P['propeller_centre'])
    write('inspection.json',report)
    return report

def transform(part,world):
    point=world.copy()
    if part=='Hull':
        point.z+=A.interpolate(P['hull_stations'],point.x)[2]-A.interpolate(OLD['hull_stations'],point.x)[2]
    elif part in ['Nacelle','PropHub']:
        point.z+=P['propeller_centre'][2]-OLD['propeller_centre'][2]
    elif part in ['FloatL','FloatR','FloatFittingsL','FloatFittingsR','Pylon']:
        point.z-=P['float_support_lowering_cm']
    elif part in ['FloatStrutL','FloatStrutR']:
        # Move the float end and preserve the upper fuselage attachment.
        point.z-=P['float_support_lowering_cm']*min(1,max(0,(abs(point.y)-46)/(125-46)))
    return point

def revise():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==(OUT/'ReferenceFloatplane-finished.blend').resolve()
    assert not bpy.context.scene.get('straight_nose_revision'), 'Do not apply a displacement twice'
    report=[]
    for obj in bpy.context.scene.objects:
        if 'reference_part' not in obj:continue
        part=obj['reference_part']; uv=[tuple(u.uv) for u in obj.data.uv_layers.active.data] if obj.data.uv_layers else []
        faces=[tuple(f.vertices) for f in obj.data.polygons]
        if part in ['Nacelle','PropHub']:
            obj.location.z+=P['propeller_centre'][2]-OLD['propeller_centre'][2]
            obj['pivot_unreal_cm']=[obj.location.x,-obj.location.y,obj.location.z]
        elif part in ['Hull','FloatL','FloatR','FloatFittingsL','FloatFittingsR','Pylon','FloatStrutL','FloatStrutR']:
            inverse=obj.matrix_world.inverted()
            for v in obj.data.vertices:v.co=inverse@transform(part,obj.matrix_world@v.co)
            obj.data.update()
        assert faces==[tuple(f.vertices) for f in obj.data.polygons]
        assert uv==([tuple(u.uv) for u in obj.data.uv_layers.active.data] if obj.data.uv_layers else [])
        report.append(dict(part=part,uv_and_topology_preserved=True,pivot=list(obj['pivot_unreal_cm'])))
    # Keep the procedural bake source aligned for future paint edits, while
    # retaining today's exact baked atlas and its weathering.
    proxy=bpy.data.objects['ReferenceBakeProxy'];inverse=proxy.matrix_world.inverted();roles={}
    for face in proxy.data.polygons:
        part=proxy.data.materials[face.material_index].name.rsplit('_',1)[0]
        for i in face.vertices:
            assert i not in roles or roles[i]==part
            roles[i]=part
    for i,part in roles.items():
        v=proxy.data.vertices[i];v.co=inverse@transform(part,proxy.matrix_world@v.co)
    proxy.data.update()
    buoy=json.loads((OUT/'buoyancy.json').read_text())
    for row in buoy:
        for v in row['vertices_cm']:v[2]-=P['float_support_lowering_cm']
    (OUT/'buoyancy.json').write_text(json.dumps(buoy,indent=2)+'\n')
    bpy.context.scene['straight_nose_revision']=1
    for kind in ['Base','ORM','Normal']:
        image=bpy.data.images['T_Reference_'+kind]
        image.filepath='//T_Reference_'+kind+'.png'
        if not image.packed_file:image.pack()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'ReferenceFloatplane-finished.blend'))
    write('revision.json',dict(result='SOURCE_REVISED',parts=report,prop_radius_unchanged=P['propeller_radius']))
    return dict(result='SOURCE_REVISED',parts=len(report))

def render(view='side',stage='after'):
    scene=bpy.context.scene;cam=scene.camera
    eye,target=((0,-1900,20),(0,0,20)) if view=='side' else P['cameras']['quarter']
    cam.location=eye;cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO' if view=='side' else 'PERSP';cam.data.ortho_scale=1050;cam.data.lens=48
    scene.render.resolution_x=1600;scene.render.resolution_y=900;scene.render.resolution_percentage=100
    scene.render.filepath=str(EVIDENCE/(stage+'-'+view+'.png'));bpy.ops.render.render(write_still=True)
    # Camera changes are deliberately not part of the exported aircraft source.
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'ReferenceFloatplane-finished.blend'),use_scripts=False,load_ui=False)
    return dict(image=str(EVIDENCE/(stage+'-'+view+'.png')))

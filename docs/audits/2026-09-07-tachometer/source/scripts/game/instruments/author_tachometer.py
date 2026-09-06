"""Bound RPM-face derivative. Execute through the official Blender MCP only."""
from pathlib import Path
import hashlib
import importlib.util
import json
import math
import re
import bpy
from mathutils import Matrix, Vector

ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def primitives():
    spec=importlib.util.spec_from_file_location('_tachometer_primitives',HERE/'author_panel.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


def face_rows(mesh, polygons):
    return [{'vertices':[list(mesh.vertices[i].co) for i in p.vertices],
             'material':p.material_index,'smooth':p.use_smooth} for p in polygons]


def main(mode,run_id):
    assert mode in ('PREFLIGHT','AUTHOR') and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,69}',run_id)
    run=ROOT/'gates/p3-tachometer'/run_id;assert not run.exists();run.mkdir(parents=True)
    cfg=json.loads((HERE/'tachometer.json').read_text(encoding='utf-8'))
    layout=json.loads((HERE/'panel.json').read_text(encoding='utf-8'))
    letters=json.loads((HERE/'lettering.json').read_text(encoding='utf-8'))
    design=json.loads((ROOT/cfg['powerplant_design']).read_text(encoding='utf-8'))
    assert cfg['warning_rpm']==design['parameters']['WarningRpm']['value']
    source=ROOT/cfg['source'];out=ROOT/cfg['output']
    assert sha(source)==cfg['source_sha256'] and not out.exists()
    assert not bpy.data.is_dirty,'Inspect/save unrelated work first'
    if Path(bpy.data.filepath)!=source:bpy.ops.wm.open_mainfile(filepath=str(source))
    M=primitives();before={o.name:M.fingerprint(o) for o in bpy.data.objects if o.name!='Panel'}
    assert len(before)==84 and 'Needle_RPM' not in bpy.data.objects
    panel=bpy.data.objects['Panel'];old=panel.data
    assert not panel.modifiers and not panel.constraints and len(old.uv_layers)==0
    materials=[m.name for m in old.materials]
    assert materials==['M_Cockpit_'+n for n in ('PanelPaint','Steel','Dial','Markings','Red')]
    assert list(panel.location)==[160,0,85] and panel.matrix_world.to_scale()==Vector((1,1,1))
    origin=panel.location.copy();matrix=panel.matrix_world.copy()
    angle=math.radians(layout['panel_tilt_deg'])
    basis=Matrix(((0,math.sin(angle),-math.cos(angle)),(-1,0,0),(0,math.cos(angle),math.sin(angle))))
    inverse=basis.inverted();centre=cfg['centre_cm'];region=cfg['replacement_region']
    def removable(poly):
        if poly.material_index not in (3,4):return False
        vertices=[inverse@old.vertices[i].co for i in poly.vertices]
        return all(abs(v.x-centre[0])<region['half_width_cm'] and abs(v.y-centre[1])<region['half_height_cm']
                   and region['min_face_depth_cm']<v.z<region['max_face_depth_cm'] for v in vertices)
    removed=[p for p in old.polygons if removable(p)]
    retained=[p for p in old.polygons if not removable(p)]
    assert removed and {p.material_index for p in removed}=={3,4}
    # The RPM disc had only its white label/red INOP text in this bounded region.
    # No plate, bezel, stays, screw, other gauge or source object is replaced.
    keep=face_rows(old,retained)
    report={'mode':mode,'run_id':run_id,'result':'PREFLIGHT','acceptance_eligible':False,
            'source':cfg['source'],'source_sha256':sha(source),'config_sha256':sha(HERE/'tachometer.json'),
            'author_sha256':sha(__file__),'primitives_sha256':sha(HERE/'author_panel.py'),
            'powerplant_design_sha256':sha(ROOT/cfg['powerplant_design']),
            'removed_letter_polygons':len(removed),'preserved_panel_polygons':len(retained),
            'preserved_panel_faces_sha256':hashlib.sha256(json.dumps(keep,sort_keys=True).encode()).hexdigest(),
            'preserved_objects':before,'materials':materials}
    if mode=='AUTHOR':
        body=M.Mesh('RPM_DialPatch',materials);paint,steel,dial,white,red=materials
        font=bpy.data.fonts.load(letters['font_file'],check_existing=True)
        x,y=centre;radius=layout['gauge_radius_cm']
        body.text(cfg['label'],(x,y+cfg['label_y_cm'],2.78),cfg['label_height_cm'],white,font)
        body.text(cfg['units'],(x,y+cfg['unit_y_cm'],2.78),cfg['unit_height_cm'],white,font)
        intervals=len(cfg['numbers'])-1
        def theta(value):return math.radians(cfg['start_deg']+(cfg['end_deg']-cfg['start_deg'])*value)
        for i in range(intervals*5+1):
            t=theta(i/(intervals*5));c,s=math.cos(t),math.sin(t)
            r0=radius*(.70 if i%5==0 else .755)
            body.line((x+r0*c,y+r0*s,2.78),(x+radius*.81*c,y+radius*.81*s,2.78),
                      .085 if i%5==0 else .038,.035,white)
            if i%5==0:body.text(cfg['numbers'][i//5],(x+radius*.565*c,y+radius*.565*s,2.8),cfg['number_height_cm'],white,font)
        start=(cfg['warning_rpm']-cfg['minimum'])/(cfg['maximum']-cfg['minimum'])
        for i in range(cfg['red_arc_segments']):
            a=theta(start+(1-start)*i/cfg['red_arc_segments'])
            b=theta(start+(1-start)*(i+1)/cfg['red_arc_segments'])
            r=radius*cfg['red_arc_radius_fraction']
            body.line((x+r*math.cos(a),y+r*math.sin(a),2.8),(x+r*math.cos(b),y+r*math.sin(b),2.8),cfg['red_arc_width_cm'],.035,red)
        body.cylinder((x,y,3.10),.34,.20,steel,24)
        indices=sorted({i for p in retained for i in p.vertices});remap={v:i for i,v in enumerate(indices)}
        verts=[list(old.vertices[i].co) for i in indices];offset=len(verts)
        verts.extend(list(basis@Vector(v)) for v in body.vertices)
        faces=[tuple(remap[i] for i in p.vertices) for p in retained]+[tuple(offset+i for i in p) for p in body.faces]
        roles=[p.material_index for p in retained]+body.roles
        mesh=bpy.data.meshes.new('Panel_Tachometer_Geometry');mesh.from_pydata(verts,[],faces)
        for material in old.materials:mesh.materials.append(material)
        for i,p in enumerate(mesh.polygons):
            p.material_index=roles[i];p.use_smooth=retained[i].use_smooth if i<len(retained) else False
        mesh.update();panel.data=mesh
        assert panel.matrix_world==matrix and face_rows(mesh,list(mesh.polygons)[:len(retained)])==keep
        needle=M.Mesh('Needle_RPM',[red]);needle.line((-.6,0,0),(radius*.70,0,0),.12,.07,red)
        n=needle.object(basis,origin+basis@Vector((x,y,layout['needle_depth_cm'])))
        assert {name:M.fingerprint(bpy.data.objects[name]) for name in before}==before and len(bpy.data.objects)==86
        parts={}
        for obj in (panel,n):
            parts[obj.name]={'origin_source_cm':list(obj.location),
                'panel_relative_unreal_cm':[(obj.location-origin).x,-(obj.location-origin).y,(obj.location-origin).z],
                'vertices':len(obj.data.vertices),'polygons':len(obj.data.polygons)}
        out.mkdir(parents=True);blend=out/'S21_Tachometer.blend'
        bpy.ops.wm.save_as_mainfile(filepath=str(blend));bpy.ops.wm.open_mainfile(filepath=str(blend))
        assert {name:M.fingerprint(bpy.data.objects[name]) for name in before}==before
        assert face_rows(bpy.data.objects['Panel'].data,list(bpy.data.objects['Panel'].data.polygons)[:len(retained)])==keep
        assert sha(source)==cfg['source_sha256'] and not bpy.data.is_dirty
        report.update(result='SAVED_REOPENED_TACHOMETER_DERIVATIVE',blend=str(blend.relative_to(ROOT)),blend_sha256=sha(blend),
                      parts=parts,font_name=letters['font_name'],font_sha256=sha(letters['font_file']),font_binary_redistributed=False)
        (out/'candidate.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='')
    (run/'result.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='')
    return {k:v for k,v in report.items() if k!='preserved_objects'}

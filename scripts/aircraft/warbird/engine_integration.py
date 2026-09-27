"""Combine reviewed source files without regenerating or overwriting either source."""
import hashlib
import json
from pathlib import Path
import bpy
from . import geometry as g
from . import rear_joint

BASE=Path('D:/SeaplaneVR-Assets/aircraft/warbird-v001')
CORE=BASE/'engine-review-03/Warbird-engine.blend'
ACCESSORY=BASE/'generator-installation-01/Warbird-accessory-generator-oil-pump.blend'


def restore_registry():
    g.reset_registry()
    for obj in bpy.data.objects:
        if obj.get('part_id'):
            g.PARTS[obj['part_id']]=obj
            if obj.data.materials:g.MATERIALS[obj['material_role']]=obj.data.materials[0]
        elif obj.type=='EMPTY' and obj.get('assembly_id'):
            g.ASSEMBLIES[obj['assembly_id']]=obj


def build(output):
    out=Path(output);out.mkdir(parents=True,exist_ok=True)
    expected={CORE:'706b589af4f551eae7a38f89bb92bb61de0067d67237be981e0e43e6918c2c18',
              ACCESSORY:'07d09686c1ab7208e1dead6a278b8d0cd76fe0d998c0390a68ecebc24c0c56de'}
    for path,digest in expected.items():
        if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:raise ValueError('Reviewed source changed: '+str(path))
    bpy.ops.wm.open_mainfile(filepath=str(CORE))
    studio=bpy.data.collections.get('Review studio')
    if studio:
        for obj in list(studio.objects):bpy.data.objects.remove(obj,do_unlink=True)
    restore_registry()
    original_root=g.ASSEMBLIES['powerplant']
    with bpy.data.libraries.load(str(ACCESSORY),link=False) as (src,dst):
        dst.objects=[name for name in src.objects if name.startswith('powerplant')]
    loaded=[obj for obj in dst.objects if obj is not None]
    for obj in loaded:g.collection('Service parts' if obj.type=='MESH' else 'Service assemblies').objects.link(obj)
    bpy.context.view_layer.update()
    matrices={obj:obj.matrix_world.copy() for obj in loaded}
    source_root=next(obj for obj in loaded if obj.type=='EMPTY' and obj.get('assembly_id')=='powerplant')
    transform=g.frame((-.300,0,0),(-1,0,0),(0,1,0))
    for obj in loaded:
        if obj.parent==source_root:obj.parent=original_root
    def depth(obj):
        n=0
        while obj.parent:n+=1;obj=obj.parent
        return n
    for obj in sorted((obj for obj in loaded if obj!=source_root),key=depth):
        obj.matrix_world=transform@matrices[obj]
        bpy.context.view_layer.update()
        if obj.get('part_id'):obj['assembled_matrix']=[float(v) for row in obj.matrix_world for v in row]
    bpy.data.objects.remove(source_root,do_unlink=True)
    restore_registry()
    # Both fitted units travel with the gearbox when it is detached from the engine.
    for aid in ('powerplant.electrical.generator','powerplant.lubrication.oil_pump'):
        obj=g.ASSEMBLIES[aid];world=obj.matrix_world.copy()
        obj.parent=g.ASSEMBLIES['powerplant.accessory'];obj.matrix_world=world
    bpy.context.view_layer.update()
    record=rear_joint.build()
    summary=g.export_manifest(out/'engine-integration-manifest.json',{
        'rear_joint':record,'source_files':[{'path':str(path),'sha256':digest} for path,digest in expected.items()],
        'known_incomplete':['Induction inlet/distribution/outlet plumbing is not installed in the reserved annular chamber.',
                            'Magnetos, ignition, starter, fuel/oil/electrical systems and engine mounting remain incomplete.',
                            'Static fit checks do not establish operation, full service access, rated performance or AAA completion.',
                            'Final materials, UVs, LODs and Unreal integration remain unfinished.']})
    path=out/'Warbird-engine-accessories.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path))
    return {**summary,'source':str(path)}

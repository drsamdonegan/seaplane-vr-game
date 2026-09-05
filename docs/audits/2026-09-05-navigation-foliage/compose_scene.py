"""Author linked Blender instances from the deterministic terrain-bound placement plan."""
from pathlib import Path
import csv, hashlib, importlib.util, json, math
import bpy
import numpy as np
from mathutils import Quaternion

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('scatter_geometry_contract',HERE/'author_scatter.py')
S=importlib.util.module_from_spec(spec);spec.loader.exec_module(S)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,v):
    p=Path(p);assert not p.exists();p.parent.mkdir(exist_ok=True,parents=True);p.write_text(json.dumps(v,indent=2)+'\n')

def populate(start='0',count='4000'):
    start=int(start);count=int(count);c=S.cfg();plan=json.loads((HERE/'planned-placements.json').read_text());assert plan['config_sha256']==sha(HERE/'placement-config.json')
    assert bpy.context.scene.get('foliage_profile_id')==c['profile_id'];rows=plan['instances'][start:start+count]
    assert start==sum(1 for o in bpy.data.objects if o.get('nav_foliage_instance_id')),'Expected sequential source authoring'
    for row in rows:
        name='NAV_Veg_'+row['id'];assert name not in bpy.data.objects
        prototype=bpy.data.objects[row['prototype_id']];obj=prototype.copy();obj.name=name;bpy.context.scene.collection.objects.link(obj)
        obj.hide_render=False;obj.hide_set(False);obj.location=row['position_source_m'];obj.scale=(1,1,1);obj.rotation_mode='QUATERNION'
        q=row['quaternion_source_xyzw'];obj.rotation_quaternion=Quaternion((q[3],q[0],q[1],q[2]))
        obj['nav_foliage_instance_id']=row['id'];obj['nav_foliage_prototype']=row['prototype_id'];obj['nav_foliage_batch_id']=row['batch_id']
        obj['nav_foliage_collision']='NoCollision';obj['terrain_sector']=row['terrain']['sector'];obj['terrain_triangle_index']=row['terrain']['triangle_index']
    bpy.context.view_layer.update()
    report={'start':start,'count':len(rows),'cumulative_instances':start+len(rows),'planned_placements_sha256':sha(HERE/'planned-placements.json'),'composer_sha256':sha(__file__)}
    write(HERE/'chunks'/f'{start:06d}.json',report);return report

def saved_rows(plan):
    result=[];error=0.;rotation_error=0.
    for row in plan['instances']:
        obj=bpy.data.objects['NAV_Veg_'+row['id']];assert obj.data==bpy.data.objects[row['prototype_id']].data
        assert tuple(obj.scale)==(1,1,1) and obj.parent is None and not obj.hide_render
        position=list(obj.location);q=obj.rotation_quaternion;quat=[q.x,q.y,q.z,q.w]
        if quat[3]<0:quat=[-v for v in quat]
        error=max(error,max(abs(a-b) for a,b in zip(position,row['position_source_m'])))
        rotation_error=max(rotation_error,max(abs(a-b) for a,b in zip(quat,row['quaternion_source_xyzw'])))
        new={**row,'position_source_m':position,'quaternion_source_xyzw':quat,'position_unreal_cm':[100*position[0],-100*position[1],100*position[2]],
            'quaternion_unreal_xyzw':[-quat[0],quat[1],-quat[2],quat[3]],'source_object':obj.name}
        result.append(new)
    return result,error,rotation_error

def finish():
    plan=json.loads((HERE/'planned-placements.json').read_text());inventory=json.loads((HERE/'prototype-inventory.json').read_text());c=S.cfg()
    expected=json.loads((HERE/'navigation-before.json').read_text())
    # Compare original navigation data only. Every foliage instance shares one of24 data blocks.
    for name,prior in expected.items():
        obj=bpy.data.objects[name];row={'type':obj.type,'matrix_world':[list(x) for x in obj.matrix_world],'parent':obj.parent.name if obj.parent else None}
        if obj.type=='MESH':
            v,f=S.arrays(obj.data);row.update(vertices=len(v),triangles=len(f),vertices_sha256=hashlib.sha256(v.tobytes()).hexdigest(),triangles_sha256=hashlib.sha256(f.tobytes()).hexdigest(),materials=[m.name for m in obj.data.materials])
        assert row==prior,('Navigation changed',name)
    assert sum(1 for o in bpy.data.objects if o.get('nav_foliage_instance_id'))==plan['count']
    blend=HERE/'Island_Navigable_Foliage.blend';assert not blend.exists();bpy.ops.wm.save_as_mainfile(filepath=str(blend));bpy.ops.wm.open_mainfile(filepath=str(blend))
    rows,max_error,rotation_error=saved_rows(plan);assert max_error<.0001 and rotation_error<1e-6
    for row in inventory['prototypes']:
        obj=bpy.data.objects[row['id']];v,f=S.arrays(obj.data);a=np.load(HERE/row['array_file']);assert np.array_equal(v,a['verts']) and np.array_equal(f,a['faces'])
    prototypes={r['id']:r for r in inventory['prototypes']};batches=[];folder=HERE/'batches';folder.mkdir(exist_ok=False)
    for name in sorted(prototypes):
        items=[r for r in rows if r['prototype_id']==name]
        if not items:continue
        path=folder/(name+'.csv');fields=['instance_id','x_m','y_m','z_m','qx','qy','qz','qw','sx','sy','sz']
        with path.open('w',newline='') as out:
            writer=csv.writer(out,lineterminator='\n');writer.writerow(fields)
            for r in items:writer.writerow([r['id']]+r['position_source_m']+r['quaternion_source_xyzw']+r['scale'])
        batches.append({'id':'navveg:'+name,'prototype_id':name,'mesh':prototypes[name]['unreal_mesh'],'mesh_sha256':prototypes[name]['uasset_sha256'],
            'csv':'batches/'+path.name,'csv_sha256':sha(path),'count':len(items),'triangles_per_instance':prototypes[name]['triangles'],
            'full_lod0_triangle_instances':prototypes[name]['triangles']*len(items),'source_material_sections':len(prototypes[name]['source_slots']),
            'material_mapping':prototypes[name]['material_mapping'],'scale':[1,1,1],'collision':'NoCollision','cast_shadow':True})
    transforms=HERE/'persisted-instances.json';write(transforms,{'schema':1,'count':len(rows),'source_blend_sha256':sha(blend),'instances':rows})
    used=sum(r['full_lod0_triangle_instances'] for r in batches)
    materials={target for r in batches for target in r['material_mapping'].values()}
    material_files={}
    for target in materials:
        path=S.G/'unreal/SeaplaneVR/Content'/((target.split('.')[0].removeprefix('/Game/'))+'.uasset');assert path.exists();material_files[target]={'file':str(path),'sha256':sha(path)}
    profile={'schema':1,'profile_id':c['profile_id'],'status':'SAVED_REOPENED_FOLIAGE_SOURCE_CANDIDATE','acceptance_eligible':False,
        'source_blend':blend.name,'source_blend_sha256':sha(blend),'source_navigation_blend_sha256':c['navigation_blend_sha256'],
        'source_navigation_profile_sha256':c['navigation_profile_sha256'],'prototype_inventory':'prototype-inventory.json','prototype_inventory_sha256':sha(HERE/'prototype-inventory.json'),
        'planned_placements_sha256':sha(HERE/'planned-placements.json'),'config_sha256':sha(HERE/'placement-config.json'),'composer_sha256':sha(__file__),
        'persisted_instances':transforms.name,'persisted_instances_sha256':sha(transforms),'source_axis':'X forward/Y left/Z up, metres',
        'quaternion_format':'xyzw; source rotation acts on column vectors; Unreal reflection(-qx,+qy,-qz,+qw)',
        'unreal_position_conversion':'(100*x,-100*y,100*z)cm exactly once; prototype imports already have physical cm dimensions',
        'navigation_objects_unchanged':len(expected),'prototype_variants_available':len(prototypes),'prototype_variants_used':len(batches),
        'instance_count':len(rows),'batches':batches,'material_packages':material_files,'maximum_saved_position_error_m':max_error,'maximum_saved_quaternion_component_error':rotation_error,
        'full_lod0_triangle_instances':used,'source_material_sections_sum':sum(r['source_material_sections'] for r in batches),
        'lod_and_culling_requirement':'Retained prototypes have costly source geometry. Actual runtime LOD/cull authoring and PSVR2 frame-time measurement are required before acceptance; fullLOD0 sum is a worst-case geometry count, not a measured draw-call cost',
        'exclusions':plan['exclusions'],'grounding_requirement':'Highest visible terrain hit, sector whitelist,25deg slope cap, moss mask and five root-support samples; continuous root/body-terrain intersection is not proved',
        'limits':['No G or Unreal changes; new HISM batches only, no old-landform instance reuse','No tree scale variation or enlarged assets; all instances scale1','No leaf-quality acceptance; current retained coarse prototypes and existing bark/leaf mappings only','Reserved full-tree AABBs tested against conservative XY columns, not live runtime movement']}
    write(HERE/'runtime-profile.json',profile);assert sha(S.nav(c)/'Island_Navigable_Runtime.blend')==c['navigation_blend_sha256']
    return {k:profile[k] for k in ('source_blend_sha256','instance_count','prototype_variants_used','navigation_objects_unchanged','maximum_saved_position_error_m','full_lod0_triangle_instances','source_material_sections_sum')}

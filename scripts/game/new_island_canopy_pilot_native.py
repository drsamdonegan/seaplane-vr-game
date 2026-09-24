"""Apply the qualified twelve-tree pilot without rebuilding actors or changing poses."""
from pathlib import Path
import gzip
import json
import os
import re
import shutil
import traceback

OUTPUT = Path('D:/SeaplaneVR-Authoring/new-island/art-native')
INSPECTION = 'aaa05-canopy-v7-inspect-1'

def pose_error(a,b):
    if len(a)!=len(b):raise RuntimeError('Pilot pose count differs')
    return {k:max(abs(x-y) for s,t in zip(a,b) for x,y in zip(s[k],t[k])) for k in a[0]}

def same_target(a,b):
    return all(a[k]==b[k] for k in ('actor','component','mesh','materials')) and max(pose_error(a['poses'],b['poses']).values())<1e-10


def bounds(N,run_id):
    U=N.U;C=N.module('new_island_canopy_placement');F=N.module('place_foliage_rollout')
    out=OUTPUT/run_id;out.mkdir(exist_ok=False)
    N.clean_world(False)
    applied=json.loads((OUTPUT/'aaa05-canopy-v7-apply-3/result.json').read_text())
    if applied['pid']!=os.getpid() or applied['result']!='CANOPY_PILOT_APPLIED_UNSAVED':raise RuntimeError('Inspected pilot assignment required')
    p=json.loads((N.ROOT/'scripts/game/new_island_canopy_v7.json').read_text())
    terrain,source=C.source(N,p)
    proto=next(v for v in p['prototypes'] if v['name']==p['retained_pilot']['prototype'])
    mesh=U.load_asset(proto['mesh']);box=mesh.get_bounding_box()
    if N.xyz(mesh.get_editor_property('positive_bounds_extension'))!=[0,0,0] or N.xyz(mesh.get_editor_property('negative_bounds_extension'))!=[0,0,0]:raise RuntimeError('Inspected zero mesh extensions required')
    current=[N.xyz(box.min),N.xyz(box.max)]
    negative=[max(0,current[0][i]-proto['bounds_cm'][0][i])+.05 for i in range(3)]
    positive=[max(0,proto['bounds_cm'][1][i]-current[1][i])+.05 for i in range(3)]
    if max(positive+negative)>4:raise RuntimeError('Only measured centimetre-scale LOD bound correction permitted')
    package=N.ROOT/'unreal/SeaplaneVR/Content'/(proto['mesh'].split('.')[0][6:]+'.uasset')
    shutil.copy2(package,out/package.name)
    folder=N.ROOT/p['source_directory']
    for name in ('authoring-config.json','manifest.json'):shutil.copy2(folder/name,out/(name+'.before'))
    before_sha=N.sha(package)
    mesh.set_editor_property('positive_bounds_extension',U.Vector(*positive))
    mesh.set_editor_property('negative_bounds_extension',U.Vector(*negative))
    if not U.EditorAssetLibrary.save_loaded_asset(mesh,False):raise RuntimeError('Native crown bounds save failed')
    box=mesh.get_bounding_box();actual=[N.xyz(box.min),N.xyz(box.max)]
    if any(actual[0][i]>proto['bounds_cm'][0][i] or actual[1][i]<proto['bounds_cm'][1][i] for i in range(3)):raise RuntimeError('All source LODs must fit native mesh bounds')
    adjustment=dict(mesh=proto['mesh'],before_sha256=before_sha,after_sha256=N.sha(package),
        before_bounds_cm=current,after_bounds_cm=actual,positive_extension_cm=positive,negative_extension_cm=negative,
        source_sha256=source['source_sha256'],scope='Native culling bounds only; saved Blender geometry and placements unchanged')
    proto['mesh_sha256']=adjustment['after_sha256'];proto['native_bounds_adjustment']=adjustment
    N.write(folder/'authoring-config.json',p)
    N.write(N.ROOT/'scripts/game/new_island_canopy_v7.json',p)
    source['config_sha256']=N.sha(folder/'authoring-config.json')
    source['native_bounds_adjustment']=adjustment
    N.write(folder/'manifest.json',source)
    N.write(folder/'native-bounds-adjustment.json',adjustment)
    N.write(N.ROOT/'scripts/game/new_island_canopy_bounds_v1.json',adjustment)
    for actor in C.actors(N):
        c=F.live_hism(actor)
        if c.static_mesh==mesh:
            poses=[c.get_instance_transform(i,True) for i in range(c.get_instance_count())]
            if not c.batch_update_instances_transforms(0,poses,True,True,True):raise RuntimeError('Native HISM refresh failed')
    r=dict(result='CANOPY_NATIVE_BOUNDS_SAVED',pid=os.getpid(),adjustment=adjustment,helper_sha256=N.sha(Path(__file__)))
    N.write(out/'result.json',r)
    return json.dumps(r)


def main(N,mode,run_id):
    if mode=='BOUNDS' and re.fullmatch(r'[a-z0-9-]{1,70}',run_id):return bounds(N,run_id)
    if mode not in ('INSPECT','APPLY') or not re.fullmatch(r'[a-z0-9-]{1,70}',run_id):
        raise ValueError('Declared canopy pilot operation required')
    out=OUTPUT/run_id
    out.mkdir(exist_ok=False)
    r=dict(result='FAIL',mode='CANOPY_PILOT_'+mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)))
    try:
        U=N.U;C=N.module('new_island_canopy_placement');F=N.module('place_foliage_rollout')
        p=json.loads((N.ROOT/'scripts/game/new_island_canopy_v7.json').read_text())
        old=json.loads((N.ROOT/'scripts/game/new_island_canopy_v6.json').read_text())
        N.clean_world(False);terrain,manifest=C.source(N,p)
        dirty=list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())
        if dirty:
            recovery=json.loads((OUTPUT/'aaa05-canopy-v7-restored-2/result.json').read_text())
            if [v.get_path_name() for v in dirty]!=[N.MAP] or recovery['pid']!=os.getpid() or recovery['result']!='CANOPY_VERIFY_PASS':
                raise RuntimeError('Only the inspected, verified pilot round-trip map change is allowed')
            r['recovered_unsaved_baseline']=C.verify(N,old,out)
        map_file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
        if N.sha(map_file)!=p['retained_pilot']['expected_map_sha256']:raise RuntimeError('Pilot requires the reviewed saved baseline')
        name=p['retained_pilot']['prototype']
        matches=[a for a in C.actors(N) if a.get_actor_label()=='Island02_Canopy_'+name]
        if len(matches)!=1:raise RuntimeError('Exact reviewed group required')
        actor=matches[0];c=F.live_hism(actor)
        before=dict(actor=actor.get_path_name(),component=c.get_path_name(),mesh=c.static_mesh.get_path_name(),
                    materials=[m.get_path_name() if m else None for m in c.get_editor_property('override_materials')],
                    poses=[N.pose(c.get_instance_transform(i,True)) for i in range(c.get_instance_count())])
        if len(before['poses'])!=12 or len(before['materials'])!=4:raise RuntimeError('Exact twelve original trees required')
        N.write(out/'target-before.json',before)
        preservation,world=N.preserve_home(terrain,True)
        (out/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode()))
        if mode=='INSPECT':
            r.update(result='CANOPY_PILOT_INSPECT_PASS',verification=C.verify(N,old,out),target=before,
                     preservation=preservation,new_source_sha256=manifest['source_sha256'])
        else:
            inspected=json.loads((OUTPUT/INSPECTION/'result.json').read_text())
            if inspected['result']!='CANOPY_PILOT_INSPECT_PASS' or inspected['pid']!=os.getpid() or not same_target(inspected['target'],before):
                raise RuntimeError('Same-editor unchanged pilot inspection required')
            if inspected['new_source_sha256']!=manifest['source_sha256']:raise RuntimeError('Inspected source changed')
            proto=next(v for v in p['prototypes'] if v['name']==name)
            mesh=U.load_asset(proto['mesh']);targets=C.materials(N,p)
            oldmesh=c.static_mesh;oldmats=list(c.get_editor_property('override_materials'))
            poses=[c.get_instance_transform(i,True) for i in range(c.get_instance_count())]
            if not callable(getattr(c,'batch_update_instances_transforms',None)):raise RuntimeError('Native HISM refresh method unavailable')
            N.write(out/'hism-refresh-api.json',dict(method='batch_update_instances_transforms',documentation=c.batch_update_instances_transforms.__doc__))
            shutil.copy2(map_file,out/'L_IslandJourney_V1-before.umap')
            try:
                if not c.set_static_mesh(mesh):raise RuntimeError('Pilot mesh assignment failed')
                for i in range(4):c.set_material(i,targets[proto['materials'][i]] if i<len(proto['materials']) else None)
                if not c.batch_update_instances_transforms(0,poses,True,True,True):raise RuntimeError('Native HISM bounds refresh failed')
                # HISM spatial bounds rebuild on subsequent editor ticks. The complete
                # unchanged verifier runs in a separate CHECK before any SAVE.
                if c.static_mesh!=mesh or c.get_num_materials()!=len(proto['materials']):raise RuntimeError('Pilot binding readback differs')
                if list(c.get_editor_property('override_materials'))!=[targets[m] for m in proto['materials']]+[None]:raise RuntimeError('Pilot override readback differs')
                preserved,after=N.preserve_home(terrain,True)
                if preserved!=preservation:raise RuntimeError('Home preservation differs')
                r['pose_roundtrip_max_error']=pose_error(before['poses'],[N.pose(c.get_instance_transform(i,True)) for i in range(c.get_instance_count())])
                if max(r['pose_roundtrip_max_error'].values())>1e-10:
                    raise RuntimeError('Pilot poses changed')
            except Exception:
                c.set_static_mesh(oldmesh)
                for i,m in enumerate(oldmats):c.set_material(i,m)
                c.batch_update_instances_transforms(0,poses,True,True,True)
                r['restoration']='Original mesh/materials restored; separate CHECK required after HISM rebuild ticks'
                raise
            c.modify();actor.modify()
            (out/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after).encode()))
            r.update(result='CANOPY_PILOT_APPLIED_UNSAVED',verification='Pending separate full CHECK after HISM rebuild',preservation=preserved,
                     source_sha256=manifest['source_sha256'],changed_instances=12,unchanged_other_plants=810,
                     next_action='Use canopy v7 as canonical recipe, inspect actual views and explicitly CANOPY_SAVE.')
        N.write(out/'result.json',r)
        return json.dumps(r)
    except Exception:
        r['error']=traceback.format_exc();N.write(out/'result.json',r);raise

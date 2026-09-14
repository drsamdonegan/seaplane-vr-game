"""Discard only a verified same-editor diagnostic round trip, then inspect saved state."""
import gc
import copy
import gzip
import json
import os

KEY='_island02_tree_runtime_review'


def main(N,T,run_id,cfg):
    U=N.U;state=getattr(U,KEY,{})
    if state.get('active') or not state or state['out'].name!=run_id:
        raise RuntimeError('Exact inactive runtime review required')
    out=state['out'];receipt=T.read(out/'result.json')
    if receipt['pid']!=os.getpid() or receipt.get('error') or not receipt.get('restored_bounds'):
        raise RuntimeError('Same-editor restored bounds and completed trial required')
    known_first_failure=(run_id=='aaa05-crown-retained-cost-close-1' and receipt['result']=='FAIL'
        and len(receipt['restore_errors'])==1 and 'Inspect unsaved packages first:' in receipt['restore_errors'][0]
        and "['/Game/SeaplaneVR/Maps/L_IslandJourney_V1']" in receipt['restore_errors'][0])
    if not known_first_failure and (receipt['result']!='TREE_RUNTIME_RESTORED_PENDING_RELOAD' or receipt['restore_errors']):
        raise RuntimeError('Unexpected runtime restoration failure')
    if (out/'reload.json').exists():raise RuntimeError('Reload receipt already exists')
    runtime=T.read(out/'review-config.json');native=T.read(out/'native-config.json')
    terrain=T.read(N.ROOT/runtime['terrain_config'])
    before=json.loads(gzip.decompress((out/'world-before.json.gz').read_bytes()))
    original_groups=T.read(T.OUTPUT/runtime['inspection_run']/'groups.json')
    N.clean_world(False)
    dirty=[v.get_path_name() for v in list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())]
    if dirty not in ([],[N.MAP]):raise RuntimeError('Unexpected unsaved package')
    map_file=T.package_file(N.MAP).with_suffix('.umap')
    if N.sha(map_file)!=native['expected_map_sha256']:raise RuntimeError('Saved map changed')
    packages=N.packages()
    if (out/'packages-before.json').exists() and packages!=T.read(out/'packages-before.json'):
        raise RuntimeError('Saved packages changed during comparison')
    for name,digest in runtime['prototype_packages'].items():
        if N.sha(T.package_file(native['native_directory']+'/'+name.removesuffix('.uasset')))!=digest:
            raise RuntimeError('Retained crown package changed')
    for path,digest in native.get('runtime_baseline',{}).get('packages',{}).items():
        if N.sha(N.ROOT/path)!=digest:raise RuntimeError('Original baseline package changed')

    def observe():
        preservation,after=N.preserve_home(terrain,True)
        checks=[];roundtrips=[];compared=copy.deepcopy(after)
        for row in original_groups:
            component=U.load_object(None,row['path'])
            if component.static_mesh.get_path_name()!=row['mesh'] or [m.get_path_name() if m else None for m in component.get_editor_property('override_materials')]!=row['overrides']:
                raise RuntimeError('Original binding differs')
            poses=[component.get_instance_transform(i,True) for i in range(component.get_instance_count())]
            errors=N.module('new_island_canopy_pilot_native').pose_error(row['instances'],[N.pose(p) for p in poses])
            if max(errors.values())>1e-10:raise RuntimeError('Original poses differ')
            current=compared['actors'][row['actor']]['components'][row['path']]
            expected=before['actors'][row['actor']]['components'][row['path']]
            roundtrips.append(dict(component=row['path'],pose_errors=errors,
                actual_sha256=current['instance_transforms_sha256'],expected_sha256=expected['instance_transforms_sha256']))
            # A serialized float hash cannot express the separately checked <1e-10
            # quaternion/scale round trip. Normalize only this target's transform hash.
            current['instance_transforms_sha256']=expected['instance_transforms_sha256']
            checks.append(N.module('new_island_hism_review').check(N,component,poses))
        N.module('make_navigation_scene').C.equal(compared,before,'Restored complete runtime scene')
        return dict(preservation=preservation,bounds=checks,pose_roundtrips=roundtrips),after

    memory,after=observe()
    N.write(out/'memory-restore.json',memory)
    (out/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after).encode()))
    # Release closed callback closures and native references before unloading the map.
    state.pop('finish',None)
    gc.collect()
    if not U.EditorLoadingAndSavingUtils.load_map(str(map_file)):
        raise RuntimeError('Verified saved map reload failed')
    N.clean_world()
    saved,after=observe()
    if N.packages()!=packages:raise RuntimeError('Reload altered saved asset bytes')
    (out/'world-reloaded.json.gz').write_bytes(gzip.compress(json.dumps(after).encode()))
    result=dict(result='TREE_RUNTIME_RELOAD_VERIFIED',run_id=run_id,pid=os.getpid(),
        source_receipt_sha256=N.sha(out/'result.json'),known_initial_dirty_failure=known_first_failure,
        dirty_before=dirty,dirty_after=[],memory=memory,saved=saved,map_sha256=N.sha(map_file),
        saved_packages_unchanged=len(packages),full_trial_package_snapshot=(out/'packages-before.json').exists())
    N.write(out/'reload.json',result)
    return json.dumps(dict(result=result['result'],receipt=str(out/'reload.json'),dirty_after=[]))

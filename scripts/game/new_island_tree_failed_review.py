"""Inspect and discard the exact failed family-only temporary material-array trial."""
import copy,gc,gzip,json,os

KEY='_island02_tree_runtime_review'
def main(N,T,mode,run_id,cfg):
    U=N.U;state=getattr(U,KEY,{})
    if run_id!='aaa05-crown-family-views-1' or state.get('active') or state.get('out')!=T.OUTPUT/run_id:
        raise RuntimeError('Exact inactive family failure required')
    out=state['out'];r=T.read(out/'result.json')
    if r['pid']!=os.getpid() or r['result']!='FAIL' or 'Native same-pose HISM refresh failed' not in r['error']:
        raise RuntimeError('Inspected material-array reconstruction failure required')
    N.clean_world(False)
    runtime=T.read(out/'review-config.json');terrain=T.read(N.ROOT/runtime['terrain_config'])
    before=json.loads(gzip.decompress((out/'world-before.json.gz').read_bytes()))
    preservation,after=N.preserve_home(terrain,True)
    inspected=T.read(T.OUTPUT/runtime['inspection_run']/'groups.json')
    dirty=[p.get_path_name() for p in list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())]
    if dirty not in ([],[N.MAP]):raise RuntimeError('Unrelated unsaved package')
    if N.packages()!=T.read(out/'packages-before.json'):raise RuntimeError('Saved packages differ')
    rows=[];compared=copy.deepcopy(after)
    for old in inspected:
        component=U.load_object(None,old['path'])
        rows.append(dict(path=old['path'],count=component.get_instance_count(),mesh=component.static_mesh.get_path_name(),
          overrides=[m.get_path_name() if m else None for m in component.get_editor_property('override_materials')],
          methods=[n for n in dir(component) if 'material' in n.lower() or 'instance' in n.lower()],
          before=before['actors'][old['actor']],after=after['actors'][old['actor']]))
        compared['actors'][old['actor']]=before['actors'][old['actor']]
    N.module('make_navigation_scene').C.equal(compared,before,'All nontrial actors unchanged')
    result=dict(result='FAILED_FAMILY_INSPECTED',pid=os.getpid(),dirty=dirty,preservation=preservation,groups=rows,source_receipt_sha256=N.sha(out/'result.json'))
    if mode=='INSPECT':
        N.write(out/'failure-inspection.json',result)
        return json.dumps(dict(result=result['result'],receipt=str(out/'failure-inspection.json'),counts=[v['count'] for v in rows],methods=rows[0]['methods']))
    if mode!='RELOAD':raise ValueError(mode)
    audit=T.read(out/'failure-inspection.json')
    if audit['source_receipt_sha256']!=result['source_receipt_sha256']:raise RuntimeError('Failure receipt changed')
    # Only the five reviewed target actors differ; no saved package or unrelated
    # actor is changed. Discard this owned failed diagnostic by reloading exact map.
    state.pop('finish',None);component=None;gc.collect()
    if not U.EditorLoadingAndSavingUtils.load_map(str(T.package_file(N.MAP).with_suffix('.umap'))):raise RuntimeError('Map reload failed')
    N.clean_world();preservation,restored=N.preserve_home(terrain,True)
    N.module('make_navigation_scene').C.equal(restored,before,'Exact saved scene after failed trial')
    if N.packages()!=T.read(out/'packages-before.json'):raise RuntimeError('Saved bytes changed on reload')
    result=dict(result='FAILED_FAMILY_RELOAD_VERIFIED',pid=os.getpid(),dirty_after=[],preservation=preservation,source_receipt_sha256=N.sha(out/'result.json'))
    N.write(out/'failure-reload.json',result)
    return json.dumps(result)

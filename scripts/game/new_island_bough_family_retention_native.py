"""Retain four qualified bough groups without reconstructing their HISM components."""
from pathlib import Path
import copy,gzip,json,os,re,shutil,traceback

OUTPUT=Path('D:/SeaplaneVR-Authoring/new-island/art-native')

def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))

def main(N,mode,run_id,config_path=None):
    if mode not in ('INSPECT','APPLY') or not re.fullmatch(r'[a-z0-9-]{1,70}',run_id):
        raise ValueError('Declared bough family retention operation required')
    cfg=read(config_path or N.ROOT/'scripts/game/new_island_bough_family_retention_v1.json')
    if run_id!=cfg['apply_inspection' if mode=='INSPECT' else 'apply_run']:
        raise ValueError('Exact family retention run required')
    out=OUTPUT/run_id;out.mkdir(exist_ok=False)
    r=dict(result='FAIL',mode='BOUGH_FAMILY_RETAIN_'+mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)))
    try:
        U=N.U;C=N.module('new_island_canopy_placement');F=N.module('place_foliage_rollout')
        H=N.module('new_island_hism_review');P=N.module('new_island_canopy_pilot_native')
        old=read(N.ROOT/cfg['previous_config']);new=read(N.ROOT/cfg['new_config'])
        N.clean_world();terrain,manifest=C.source(N,new)
        qualification=read(cfg['qualification'])
        if qualification['result']!='BOUGH_PILOT_QUALIFIED' or qualification['changed_instances']!=cfg['instances']:
            raise RuntimeError('Qualified declared family required')
        for path,digest in qualification['evidence'].items():
            if N.sha(Path(path))!=digest:raise RuntimeError('Qualification evidence changed')
        file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
        if N.sha(file)!=cfg['expected_map_sha256']:raise RuntimeError('Saved baseline map differs')
        targets=[];before={}
        for prototype in cfg['prototypes']:
            matches=[a for a in C.actors(N) if a.get_actor_label()=='Island02_Canopy_'+prototype]
            if len(matches)!=1:raise RuntimeError('Exact family group required: '+prototype)
            actor=matches[0];c=F.live_hism(actor)
            poses=[c.get_instance_transform(i,True) for i in range(c.get_instance_count())]
            before[prototype]=dict(actor=actor.get_path_name(),component=c.get_path_name(),mesh=c.static_mesh.get_path_name(),
                materials=[m.get_path_name() if m else None for m in c.get_editor_property('override_materials')],
                poses=[N.pose(p) for p in poses])
            expected=next(p for p in old['prototypes'] if p['name']==prototype)
            if c.static_mesh.get_path_name()!=expected['mesh']:raise RuntimeError('Original family binding differs')
            targets.append((prototype,actor,c,poses,c.static_mesh,list(c.get_editor_property('override_materials'))))
        if sum(len(row['poses']) for row in before.values())!=cfg['instances']:raise RuntimeError('Exact instance count required')
        N.write(out/'targets-before.json',before)
        preservation,world=N.preserve_home(terrain,True)
        (out/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode()))
        if mode=='INSPECT':
            r.update(result='BOUGH_FAMILY_RETAIN_INSPECT_PASS',verification=C.verify(N,old,out),targets=before,
                preservation=preservation,source_sha256=manifest['source_sha256'])
        else:
            inspected=read(OUTPUT/cfg['apply_inspection']/'result.json')
            if inspected['result']!='BOUGH_FAMILY_RETAIN_INSPECT_PASS' or inspected['pid']!=os.getpid():
                raise RuntimeError('Same-editor family inspection required')
            if set(inspected['targets'])!=set(before) or not all(P.same_target(inspected['targets'][k],v) for k,v in before.items()):
                raise RuntimeError('Inspected family targets changed')
            if inspected['source_sha256']!=manifest['source_sha256']:raise RuntimeError('Inspected source changed')
            materials=C.materials(N,new);replacements={}
            for prototype,actor,c,poses,original_mesh,original_mats in targets:
                proto=next(p for p in new['prototypes'] if p['name']==prototype)
                mesh=U.load_asset(proto['mesh'])
                if not mesh:raise RuntimeError('Missing family mesh')
                replacements[prototype]=(mesh,[materials[m] for m in proto['materials']])
            shutil.copy2(file,out/'L_IslandJourney_V1-before.umap')
            def bind(c,poses,mesh,mats):
                c.set_editor_property('override_materials',[],notify_mode=U.PropertyAccessChangeNotifyMode.NEVER)
                if c.static_mesh!=mesh and not c.set_static_mesh(mesh):raise RuntimeError('Family mesh assignment failed')
                for i,m in enumerate(mats):c.set_material(i,m)
                if U.load_object(None,c.get_path_name())!=c or c.get_instance_count()!=len(poses):
                    raise RuntimeError('Binding reconstructed HISM')
                H.refresh(c,poses)
                if c.static_mesh!=mesh or list(c.get_editor_property('override_materials'))!=mats:
                    raise RuntimeError('Binding readback differs')
            changed=[];errors={}
            try:
                for prototype,actor,c,poses,original_mesh,original_mats in targets:
                    changed.append((c,poses,original_mesh,original_mats))
                    bind(c,poses,*replacements[prototype])
                    errors[prototype]=P.pose_error(before[prototype]['poses'],[N.pose(c.get_instance_transform(i,True)) for i in range(len(poses))])
                    if max(errors[prototype].values())>1e-10:raise RuntimeError('Target poses changed')
                preserved,after=N.preserve_home(terrain,True)
                if preserved!=preservation:raise RuntimeError('Home preservation differs')
                a=copy.deepcopy(world);b=copy.deepcopy(after)
                for row in before.values():
                    a['actors'][row['actor']]['components'].pop(row['component'])
                    b['actors'][row['actor']]['components'].pop(row['component'])
                N.module('make_navigation_scene').C.equal(b,a,'Scene outside declared retained bough components')
            except Exception:
                failures=[]
                for c,poses,mesh,mats in reversed(changed):
                    try:bind(c,poses,mesh,mats)
                    except Exception:failures.append(traceback.format_exc())
                r.update(restoration='Own original bindings restored where possible; separate old-config CHECK required after HISM ticks',restore_errors=failures)
                raise
            for prototype,actor,c,poses,original_mesh,original_mats in targets:c.modify();actor.modify()
            (out/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after).encode()))
            r.update(result='BOUGH_FAMILY_RETAIN_APPLIED_UNSAVED',changed_groups=len(targets),changed_instances=cfg['instances'],unchanged_other_plants=822-cfg['instances'],
                pose_roundtrip_max_error=errors,source_sha256=manifest['source_sha256'],preservation=preserved,
                next_action='Switch canonical canopy config to '+cfg['new_config']+'; separate full CANOPY_CHECK then CANOPY_SAVE. No layout change.')
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:
        r['error']=traceback.format_exc();N.write(out/'result.json',r);raise

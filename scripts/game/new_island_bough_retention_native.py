"""Retain exactly the qualified A01 bough group; save only after a separate full check."""
from pathlib import Path
import gzip,json,os,re,shutil,traceback

OUTPUT=Path('D:/SeaplaneVR-Authoring/new-island/art-native')

def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))

def main(N,mode,run_id):
    if mode not in ('INSPECT','APPLY') or not re.fullmatch(r'[a-z0-9-]{1,70}',run_id):
        raise ValueError('Declared bough retention operation required')
    cfg=read(N.ROOT/'scripts/game/new_island_bough_retention_v1.json')
    if run_id!=cfg['apply_inspection' if mode=='INSPECT' else 'apply_run']:
        raise ValueError('Exact retention run required')
    out=OUTPUT/run_id;out.mkdir(exist_ok=False)
    r=dict(result='FAIL',mode='BOUGH_RETAIN_'+mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)))
    try:
        U=N.U;C=N.module('new_island_canopy_placement');F=N.module('place_foliage_rollout')
        H=N.module('new_island_hism_review');P=N.module('new_island_canopy_pilot_native')
        old=read(N.ROOT/cfg['previous_config']);new=read(N.ROOT/cfg['new_config'])
        N.clean_world();terrain,manifest=C.source(N,new)
        qualification=read(cfg['qualification'])
        if qualification['result']!='BOUGH_PILOT_QUALIFIED' or qualification['changed_instances']!=cfg['instances']:
            raise RuntimeError('Qualified seventeen-tree pilot required')
        for path,digest in qualification['evidence'].items():
            if N.sha(Path(path))!=digest:raise RuntimeError('Qualification evidence changed')
        file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
        if N.sha(file)!=cfg['expected_map_sha256']:raise RuntimeError('Saved baseline map differs')
        matches=[a for a in C.actors(N) if a.get_actor_label()=='Island02_Canopy_'+cfg['prototype']]
        if len(matches)!=1:raise RuntimeError('Exact A01 group required')
        actor=matches[0];c=F.live_hism(actor)
        poses=[c.get_instance_transform(i,True) for i in range(c.get_instance_count())]
        before=dict(actor=actor.get_path_name(),component=c.get_path_name(),mesh=c.static_mesh.get_path_name(),
            materials=[m.get_path_name() if m else None for m in c.get_editor_property('override_materials')],
            poses=[N.pose(p) for p in poses])
        if len(poses)!=cfg['instances']:raise RuntimeError('Exact instance count required')
        N.write(out/'target-before.json',before)
        preservation,world=N.preserve_home(terrain,True)
        (out/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode()))
        if mode=='INSPECT':
            r.update(result='BOUGH_RETAIN_INSPECT_PASS',verification=C.verify(N,old,out),target=before,
                preservation=preservation,source_sha256=manifest['source_sha256'])
        else:
            inspected=read(OUTPUT/cfg['apply_inspection']/'result.json')
            if inspected['result']!='BOUGH_RETAIN_INSPECT_PASS' or inspected['pid']!=os.getpid() or not P.same_target(inspected['target'],before):
                raise RuntimeError('Same-editor unchanged target inspection required')
            if inspected['source_sha256']!=manifest['source_sha256']:raise RuntimeError('Inspected source changed')
            proto=next(p for p in new['prototypes'] if p['name']==cfg['prototype'])
            mesh=U.load_asset(proto['mesh']);materials=C.materials(N,new)
            replacements=[materials[m] for m in proto['materials']]
            original_mesh=c.static_mesh;original_mats=list(c.get_editor_property('override_materials'))
            shutil.copy2(file,out/'L_IslandJourney_V1-before.umap')
            def bind(mesh,mats):
                c.set_editor_property('override_materials',[],notify_mode=U.PropertyAccessChangeNotifyMode.NEVER)
                if not c.set_static_mesh(mesh):raise RuntimeError('Bough mesh assignment failed')
                for i,m in enumerate(mats):c.set_material(i,m)
                if U.load_object(None,c.get_path_name())!=c or c.get_instance_count()!=len(poses):
                    raise RuntimeError('Binding reconstructed HISM')
                H.refresh(c,poses)
                if c.static_mesh!=mesh or list(c.get_editor_property('override_materials'))!=mats:
                    raise RuntimeError('Binding readback differs')
            try:
                bind(mesh,replacements)
                errors=P.pose_error(before['poses'],[N.pose(c.get_instance_transform(i,True)) for i in range(len(poses))])
                if max(errors.values())>1e-10:raise RuntimeError('Target poses changed')
                preserved,after=N.preserve_home(terrain,True)
                if preserved!=preservation:raise RuntimeError('Home preservation differs')
                # All actors and every other component must remain byte-for-byte represented.
                a,b=world['actors'][before['actor']]['components'],after['actors'][before['actor']]['components']
                target_path=before['component'];original_record=a.pop(target_path);changed_record=b.pop(target_path)
                N.module('make_navigation_scene').C.equal(after,world,'Scene outside retained bough component')
                a[target_path]=original_record;b[target_path]=changed_record
            except Exception:
                bind(original_mesh,original_mats)
                r['restoration']='Original binding restored; separate old-config CHECK required after HISM ticks'
                raise
            c.modify();actor.modify()
            (out/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after).encode()))
            r.update(result='BOUGH_RETAIN_APPLIED_UNSAVED',changed_instances=cfg['instances'],unchanged_other_plants=822-cfg['instances'],
                pose_roundtrip_max_error=errors,source_sha256=manifest['source_sha256'],preservation=preserved,
                next_action='Switch canonical canopy config to v14; separate full CANOPY_CHECK then CANOPY_SAVE. No layout change.')
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:
        r['error']=traceback.format_exc();N.write(out/'result.json',r);raise

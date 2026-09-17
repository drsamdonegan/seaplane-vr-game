"""Inspect and isolate the arch water discontinuity through the official Unreal MCP."""
from pathlib import Path
import copy,gzip,json,os,time,traceback

H=Path(__file__).parent
KEY='_island02_arch_water1'
MAP_SHA='cc4247d59d88dc66250384b1c9ede7dadb7f3549a4b2ee64668ca9acf9df6ae1'

def main(N,mode,run_id):
    U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native')
    V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit')
    def observe():return O.observe(U,V)
    s=getattr(U,KEY,None)
    if mode=='STATUS':return json.dumps(dict(active=bool(s and s.get('active')),record=s.get('record') if s else None))
    assert not s or not s.get('active'),'Prior capture still active'
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    r=dict(result='FAIL',mode=mode,pid=os.getpid())
    map_file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    try:
        world=N.clean_world();assert N.sha(map_file)==MAP_SHA
        water=W.recipe();sea=U.load_object(None,water['component']);assert sea.get_material(0).get_path_name()==water['candidate_material']
        p=json.loads((N.ROOT/'artifacts/islands/island_02/massing-v035/runtime-config.json').read_text())
        if mode=='INSPECT':
            before=observe();V.C.equal(before,json.loads(gzip.decompress((H.with_name('massing-v035')/'retained-world.json.gz').read_bytes())),'Canonical V35 world exact')
            material=sea.get_material(0).get_editor_property('parent');sig,graph=W.graph_proof(N,material)
            N.write(out/'water-graph.json',graph);rows=[]
            for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
                for c in actor.get_components_by_class(U.StaticMeshComponent):
                    mats=[m.get_path_name() if m else None for m in c.get_materials()]
                    if not any(m and any(k in m.lower() for k in ('water','ocean','seabed')) for m in mats):continue
                    rows.append(dict(actor=actor.get_actor_label(),component=c.get_path_name(),mesh=c.static_mesh.get_path_name() if c.static_mesh else None,materials=mats,transform=N.pose(c.get_world_transform()),visible=c.get_editor_property('visible')))
            N.write(out/'water-components.json',rows)
            s=dict(active=False,pid=os.getpid(),world=before,packages=N.packages());setattr(U,KEY,s)
            (out/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode()));N.write(out/'packages-before.json',s['packages'])
            r.update(result='ARCH_WATER_INSPECT_PASS',graph_signature=sig,components=len(rows),cvars={k:U.SystemLibrary.get_console_variable_string_value(k) for k in ('r.RefractionQuality','r.ReflectionEnvironment','r.ForwardShading','r.MSAACount')})
            N.write(out/'result.json',r);return json.dumps(r)
        assert s and s['pid']==os.getpid(),'Fresh inspection required'
        V.C.equal(observe(),s['world'],'Exact world before diagnostic');assert N.packages()==s['packages']
        if mode=='INSPECT_TERRAIN':
            rows=[];graphs={}
            for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
                if not actor.get_actor_label().startswith('Island02_SM_Island02_'):continue
                c=actor.static_mesh_component;mesh=c.static_mesh
                for slot,m in enumerate(c.get_materials()):
                    parent=m.get_editor_property('parent') if isinstance(m,U.MaterialInstanceConstant) else m
                    rows.append(dict(actor=actor.get_actor_label(),role=str(mesh.get_editor_property('static_materials')[slot].material_slot_name),material=m.get_path_name(),parent=parent.get_path_name()))
                    if parent.get_path_name() not in graphs:
                        signature,graph=W.graph_proof(N,parent);graphs[parent.get_path_name()]=dict(signature=signature,graph=graph)
            N.write(out/'terrain-shaders.json',dict(bindings=rows,graphs=graphs));N.clean_world();r.update(result='ARCH_TERRAIN_SHADERS_INSPECTED',bindings=len(rows),materials=len(graphs));N.write(out/'result.json',r);return json.dumps(r)
        camera='arch_passage'
        if mode.endswith('_AERIAL'):mode=mode.removesuffix('_AERIAL');camera='whole_island'
        if mode.endswith('_HOME'):mode=mode.removesuffix('_HOME');camera='home'
        assert mode in ('BASELINE','NO_REFRACTION','NO_WATER','ORIGINAL_OPTICS','NO_SHADOWS','NO_REFLECTION','FLAT_WATER')
        controls={'NO_REFRACTION':{'r.RefractionQuality':'0'},'NO_SHADOWS':{'r.ShadowQuality':'0'},'NO_REFLECTION':{'r.ReflectionEnvironment':'0'}}.get(mode,{})
        oldc={k:U.SystemLibrary.get_console_variable_string_value(k) for k in controls};assert all(oldc.values())
        oldmat=sea.get_material(0);oldvis=sea.get_editor_property('visible')
        editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        oldcamera=editor.get_level_viewport_camera_info();oldgame=level.editor_get_game_view()
        s.update(active=True,handle=None,started=time.perf_counter(),captured=False,in_tick=False)
        r.update(result='RUNNING',camera=camera,original_cvars=oldc,temporary_cvars=controls);s['record']=r
        def finish(error=None):
            if not s['active']:return
            s['active']=False
            if s['handle'] is not None:U.unregister_slate_post_tick_callback(s['handle'])
            failures=[]
            try:
                if sea.get_material(0)!=oldmat:sea.set_material(0,oldmat)
                if sea.get_editor_property('visible')!=oldvis:sea.set_visibility(oldvis,False)
                for k,v in oldc.items():
                    U.SystemLibrary.execute_console_command(world,k+' '+v);assert U.SystemLibrary.get_console_variable_string_value(k)==v
                editor.set_level_viewport_camera_info(*oldcamera);level.editor_set_game_view(oldgame)
                V.C.equal(observe(),s['world'],'Full world restored after water diagnostic')
                assert N.packages()==s['packages'] and N.sha(map_file)==MAP_SHA
                N.clean_world()
            except Exception:failures.append(traceback.format_exc())
            r.update(result='ARCH_WATER_DIAGNOSTIC_RESTORED' if not error and not failures else 'FAIL',error=error,restore_errors=failures,elapsed=time.perf_counter()-s['started']);N.write(out/'result.json',r)
        try:
            for k,v in controls.items():U.SystemLibrary.execute_console_command(world,k+' '+v)
            if mode=='NO_WATER':sea.set_visibility(False,False)
            if mode=='ORIGINAL_OPTICS':sea.set_material(0,U.load_asset('/Game/SeaplaneVR/Islands/Island02/Water_V1/MI_Island02_Water'))
            if mode=='FLAT_WATER':
                flat=U.load_asset('/Engine/BasicShapes/BasicShapeMaterial');assert flat and flat.get_editor_property('blend_mode')==U.BlendMode.BLEND_OPAQUE
                r['temporary_material']=flat.get_path_name();sea.set_material(0,flat)
            p['review_cameras_local_m']=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views']
            def tick(delta):
                if s['in_tick']:return
                s['in_tick']=True
                try:
                    elapsed=time.perf_counter()-s['started']
                    if elapsed>50:finish('50 second capture watchdog');return
                    if not s['captured'] and elapsed>2:
                        r['capture']=W.home_view(N,out) if camera=='home' else N.capture_view(p,out,camera)
                        s['captured']=True;N.write(out/'result.json',r)
                    elif s['captured']:
                        path=Path(r['capture']['image'])
                        if path.exists() and path.stat().st_size>12:
                            with path.open('rb') as f:f.seek(-12,2);tail=f.read()
                            if tail==b'\x00\x00\x00\x00IEND\xaeB`\x82':r['image_sha256']=N.sha(path);finish()
                except Exception:finish(traceback.format_exc())
                finally:s['in_tick']=False
            s['handle']=U.register_slate_post_tick_callback(tick);N.write(out/'result.json',r)
            return json.dumps(dict(result='RUNNING',receipt=str(out/'result.json')))
        except Exception:finish(traceback.format_exc());raise
    except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise

"""Owned, serial home-canopy art authoring through the existing Unreal MCP tool."""
from pathlib import Path
import os,json,gzip,runpy,math
H=Path(__file__).parent;OWNER=None;KEY='_aaa204_home_canopy'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def verify(N,s,w):
    import copy
    candidate=copy.deepcopy(w)
    for i,g in enumerate(s['groups']):
        c=N.U.find_object(None,g['component']);active=str(i) in s.get('applied',[])
        assert c.get_editor_property('instance_start_cull_distance')==(750000 if active else g['start'])
        assert c.get_editor_property('instance_end_cull_distance')==(800000 if active else g['end'])
        if active:
            now=candidate['actors'][g['actor']]['components'][g['component']];old=s['before']['actors'][g['actor']]['components'][g['component']];p=s['prepared'][str(i)]
            assert now['mesh']==p['candidate'];now['mesh']=old['mesh']
            assert now['materials'][:len(old['materials'])]==old['materials'] and now['materials'][-1]==p['material'];now['materials']=old['materials']
    assert stable(candidate)==stable(s['before']),'Unexpected scene change outside home canopy meshes and cull distances'
def main(N,mode,run_id):
    U=N.U;assert os.getpid()==OWNER;world=N.clean_world(mode=='OPEN')
    actors=U.get_editor_subsystem(U.EditorActorSubsystem);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem)
    level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');s=getattr(U,KEY,None)
    r=dict(mode=mode,pid=os.getpid())
    if mode=='OPEN':
        assert s is None;before=O.observe(U,V)
        expected=json.loads(gzip.decompress((H.with_name('home-lagoon-geology-v003')/'world-after.json.gz').read_bytes()))
        assert stable(before)==stable(expected)
        groups=[]
        for a in actors.get_all_level_actors():
            if not a.get_actor_label().startswith('NAV_Veg_SM_Veg_broadleaf'):continue
            c=a.get_component_by_class(U.HierarchicalInstancedStaticMeshComponent);m=c.static_mesh
            groups.append(dict(actor=a.get_path_name(),label=a.get_actor_label(),component=c.get_path_name(),mesh=m.get_path_name(),
                instances=c.get_instance_count(),start=c.get_editor_property('instance_start_cull_distance'),end=c.get_editor_property('instance_end_cull_distance'),
                min_draw=c.get_editor_property('min_draw_distance'),cached_max=c.get_editor_property('cached_max_draw_distance'),ld_max=c.get_editor_property('ld_max_draw_distance'),
                lod_screens=list(sub.get_lod_screen_sizes(m)),triangles=[m.get_num_triangles(i) for i in range(m.get_num_lods())],
                materials=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())],
                lod_scale=c.get_lod_distance_scale(),forced_lod=c.get_editor_property('forced_lod_model'),bounds_min=N.xyz(m.get_bounding_box().min),bounds_max=N.xyz(m.get_bounding_box().max)))
        assert len(groups)==18 and sum(g['instances'] for g in groups)==3770
        s=dict(before=before,groups=groups,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),selection=actors.get_selected_level_actors());setattr(U,KEY,s)
        (H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0));N.write(H/'groups.json',groups)
        r.update(result='SAVED_HOME_CANOPY_INSPECTED',actors=len(before['actors']),groups=18,trees=3770,unique_meshes=len({g['mesh'] for g in groups}),first=groups[0])
    elif mode.startswith('PREPARE_'):
        assert s
        r.update(runpy.run_path(str(H/'native-crowns.py'))['prepare'](N,s,int(mode[8:])))
    elif mode in ('SELECT_PREPARED','SELECT_ORIGINAL'):
        assert s;active=list(s.get('prepared',{})) if mode=='SELECT_PREPARED' else []
        for i,g in enumerate(s['groups']):
            c=U.find_object(None,g['component']);p=s['prepared'][str(i)]['candidate'] if str(i) in active else g['mesh']
            if c.static_mesh.get_path_name()!=p:assert c.set_static_mesh(U.load_asset(p))
            c.set_cull_distances(750000 if str(i) in active else g['start'],800000 if str(i) in active else g['end'])
        s['applied']=active;r.update(result='CANOPY_SCENERY_PREVIEW_SELECTED',groups=len(active))
    elif mode=='INSPECT_NORMAL':
        assert s;W=N.module('new_island_water_native');m=U.load_asset(s['prepared']['0']['material']);sig,graph=W.graph_proof(N,m)
        r.update(result='NORMAL_GRAPH_INSPECTED',nodes=[n for n in graph['nodes'] if n['class'] in ['MaterialExpressionCustom','MaterialExpressionVertexInterpolator']],errors=list(U.MaterialEditingLibrary.recompile_material(m)))
    elif mode in ('INSPECT_SAVE','SAVE'):
        assert s and len(s.get('prepared',{}))==18 and len(s.get('applied',[]))==18
        r.update(runpy.run_path(str(H/'native-save.py'))['main'](N,s,mode,O,V,verify))
    elif mode=='CLOSE_SAVED':
        assert s and s.get('saved');verify(N,s,O.observe(U,V));N.clean_world()
        assert stable(O.observe(U,V))==stable(s['after'])
        ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set()
        r['result']='SAVED_HOME_CANOPY_CLOSED';N.write(H/(run_id+'.json'),r)
        U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
    elif mode=='FIX_NORMAL':
        assert s and len(s['prepared'])==18;E=U.MaterialEditingLibrary;rows=[]
        for p in s['prepared'].values():
            m=U.load_asset(p['material']);W=N.module('new_island_water_native');sig,graph=W.graph_proof(N,m)
            custom=U.find_object(None,next(n['node'] for n in graph['nodes'] if n['class']=='MaterialExpressionCustom'))
            candidates=[n for n in graph['nodes'] if n['class']=='MaterialExpressionVertexInterpolator'];assert len(candidates)<=1
            v=U.find_object(None,candidates[0]['node']) if candidates else E.create_material_expression(m,U.MaterialExpressionVertexInterpolator,-80,-200)
            custom.set_editor_property('code',custom.get_editor_property('code').replace('Q.z+=0.35','Q.z+=1e-6'))
            assert E.connect_material_expressions(custom,'',v,'VS');assert E.connect_material_property(v,'PS',U.MaterialProperty.MP_NORMAL)
            errors=list(E.recompile_material(m));assert not errors,(m.get_path_name(),errors);rows.append(m.get_path_name())
        N.write(H/'normal-stage-fix.json',dict(materials=rows,result='VERTEX_NORMAL_MOVED_TO_INTERPOLATOR'))
        r.update(result='DISTANT_NORMAL_STAGE_CORRECTED',materials=len(rows))
    elif mode=='MATERIALS':
        assert s;W=N.module('new_island_water_native');rows={}
        for path in sorted({p for g in s['groups'] for p in g['materials'] if p}):
            m=U.load_asset(path);base=m.get_editor_property('parent') if isinstance(m,U.MaterialInstanceConstant) else m
            signature,graph=W.graph_proof(N,base)
            rows[path]=dict(parent=base.get_path_name(),signature=signature,graph=graph,parameters=dict(scalars=[str(x) for x in m.get_editor_property('scalar_parameter_values')],vectors=[str(x) for x in m.get_editor_property('vector_parameter_values')],textures=[str(x) for x in m.get_editor_property('texture_parameter_values')]) if isinstance(m,U.MaterialInstanceConstant) else {})
        N.write(H/'materials.json',rows);r.update(result='CANOPY_MATERIALS_INSPECTED',materials=list(rows))
    elif mode=='TEXTURES':
        assert s;rows={}
        for mat in read(H/'materials.json').values():
            for node in mat['graph']['nodes']:
                path=node['properties'].get('texture')
                if not path or path in rows:continue
                tex=U.load_asset(path);data=tex.get_editor_property('asset_import_data')
                rows[path]=dict(sources=list(data.extract_filenames()),srgb=tex.get_editor_property('srgb'),compression=str(tex.get_editor_property('compression_settings')))
        slots={g['mesh']:[sub.get_lod_material_slot(U.load_asset(g['mesh']),1,j) for j in range(U.load_asset(g['mesh']).get_num_sections(1))] for g in s['groups']}
        N.write(H/'texture-sources.json',rows);N.write(H/'section-slots.json',slots)
        r.update(result='TEXTURE_SOURCE_AND_SECTION_MAPPING_INSPECTED',textures=len(rows),meshes=len(slots))
    elif mode=='GEOMETRY':
        assert s;rows=[]
        for path in sorted({g['mesh'] for g in s['groups']}):
            m=U.load_asset(path);sections=[]
            for j in range(m.get_num_sections(1)):
                d=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,1,j)
                sections.append(dict(index=j,vertices=[N.xyz(v) for v in d[0]],triangles=list(d[1]),normals=[N.xyz(v) for v in d[2]],uvs=[[v.x,v.y] for v in d[3]]))
            p=H/(m.get_name()+'-lod1.json.gz');p.write_bytes(gzip.compress(json.dumps(dict(mesh=path,lod=1,sections=sections)).encode(),mtime=0))
            rows.append(dict(mesh=path,file=p.name,sha256=N.sha(p),triangles=sum(len(x['triangles'])//3 for x in sections)))
        N.write(H/'geometry-manifest.json',rows);r.update(result='CURRENT_MID_CANOPY_SOURCE_EXPORTED',meshes=len(rows),triangles=sum(x['triangles'] for x in rows))
    elif mode.startswith('POSE_'):
        assert s;v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];q=v['target_cm'];d=[b-a for a,b in zip(p,q)]
        rot=U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0)
        ed.set_level_viewport_camera_info(U.Vector(*p),rot);level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='SCENERY_VIEW_POSED'
    elif mode=='CLOSE':
        assert s and stable(O.observe(U,V))==stable(s['before'])
        ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.set_selected_level_actors(s['selection'])
        r['result']='READ_ONLY_CANOPY_INSPECTION_CLOSED';N.write(H/(run_id+'.json'),r)
        U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
    else:raise ValueError(mode)
    verify(N,s,O.observe(U,V))
    N.write(H/(run_id+'.json'),r);return json.dumps(r)

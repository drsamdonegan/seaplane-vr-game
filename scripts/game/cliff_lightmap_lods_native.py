"""Serial MCP extension of the unbound pilot to four source-authored LODs."""
from pathlib import Path
import json,gzip,os,re,traceback,shutil
import unreal as U
from importlib.util import spec_from_file_location,module_from_spec
ROOT=Path(__file__).resolve().parents[2]
def module(name,file):
    s=spec_from_file_location(name,ROOT/'scripts/game'/file);m=module_from_spec(s);s.loader.exec_module(m);return m
C=module('_cliff_lod_native_shared','cliff_lightmap_native.py')
BASE=ROOT/'gates/mcp/cliff-lightmap-fresh-close-1'
SOURCE=ROOT/'artifacts/environment/cliff-lightmap-lods-v2'
PACKAGE='SeaplaneVR/Environment/LightmapPilot_V1/'+C.NAME+'.uasset'

def read_lod(mesh,lod,out,S,F,channels=3,include_source=True):
    d=mesh.get_static_mesh_description(lod) if include_source else None;triangles=[]
    for index in range(d.get_triangle_count() if include_source else 0):
        tid=U.TriangleID(id_value=index);S.require(d.is_triangle_valid(tid),'Dense source triangles required');corners=[]
        for c in d.get_triangle_vertex_instances(tid):
            p=d.get_vertex_position(d.get_vertex_instance_vertex(c));v=[p.x,p.y,p.z]
            for channel in range(channels):q=d.get_vertex_instance_uv(c,channel);v.extend([q.x,q.y])
            corners.append(v)
        triangles.append(corners)
    F.world_file(out/'source.json.gz',dict(triangles=triangles))
    dynamic=U.new_object(U.DynamicMesh);options=U.GeometryScriptCopyMeshFromAssetOptions();options.request_tangents=True
    dynamic,outcome=U.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(mesh,dynamic,options,U.GeometryScriptMeshReadLOD(lod_type=U.GeometryScriptLODType.RENDER_DATA,lod_index=lod),False)
    S.require(outcome==U.GeometryScriptOutcomePins.SUCCESS,'Render copy failed');triangles=[]
    for index in range(dynamic.get_triangle_count()):
        valid,a,b,c=U.GeometryScript_MeshQueries.get_triangle_positions(dynamic,index)
        dynamic,basis,n,t,bt=U.GeometryScript_MeshQueries.get_triangle_normal_tangents(dynamic,index);S.require(valid and basis,'Complete basis required')
        corners=[[p.x,p.y,p.z,nn.x,nn.y,nn.z,tt.x,tt.y,tt.z,bb.x,bb.y,bb.z] for p,nn,tt,bb in zip([a,b,c],[n.vector0,n.vector1,n.vector2],[t.vector0,t.vector1,t.vector2],[bt.vector0,bt.vector1,bt.vector2])]
        for channel in range(channels):
            u,v,w,valid_uv=U.GeometryScript_MeshQueries.get_triangle_u_vs(dynamic,channel,index);S.require(valid_uv,'All UV channels required')
            for row,q in zip(corners,[u,v,w]):row.extend([q.x,q.y])
        triangles.append(corners)
    F.world_file(out/'render.json.gz',dict(triangles=triangles))
    return dict(source_sha256=S.sha(out/'source.json.gz'),render_sha256=S.sha(out/'render.json.gz'))

def main(mode,run_id):
    W=module('_cliff_lod_world','water_discontinuity.py');A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
    S.require(mode in ['INSPECT','IMPORT','SAVE','CLOSE','READ_0','READ_1','READ_2','READ_3'],'Fixed LOD operation')
    S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id),'Safe run ID');out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Retain receipts');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),production_bound=False)
    try:
        base=S.read(BASE/'result.json');pins=base['packages'];world=json.loads(gzip.decompress((BASE/'world-after.json.gz').read_bytes()))
        S.compare_world(O.observe(U,N),world,N.C);current=A.packages()
        S.require(set(current)==set(pins) and all(current[k]==v for k,v in pins.items() if k!=PACKAGE),'Production packages changed')
        allowed={C.PATH} if mode.startswith('READ_') or mode=='SAVE' else set()
        S.require(set(O.dirty_package_names(U))<=allowed,'Unexpected initial dirt')
        mesh=U.load_asset(C.PATH);original=U.load_asset(C.ORIGINAL);S.require(isinstance(mesh,U.StaticMesh),'Saved pilot required')
        sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);r['before']=C.facts(mesh)
        if mode=='INSPECT':
            S.require(current==pins and mesh.get_num_lods()==1,'Expected LOD0-only saved pilot')
            shutil.copyfile(ROOT/'unreal/SeaplaneVR/Content'/PACKAGE,out/'pilot-before.uasset')
            r['backup_sha256']=S.sha(out/'pilot-before.uasset');r['original']=C.facts(original);r['original_screens']=list(sub.get_lod_screen_sizes(original))
        if mode=='IMPORT':
            inspected=S.read(ROOT/'gates/mcp/cliff-lods-inspect-1/result.json');S.require(inspected['result']=='CLIFF_LODS_INSPECT_PASS' and current==pins and mesh.get_num_lods()==1,'Inspected unchanged pilot required')
            verified=S.read(SOURCE/'fbx-verification.json');S.require(verified['status']=='PASS','Verified source exports required')
            for row in verified['lods']:
                file=SOURCE/'export'/(row['name']+'.fbx');S.require(S.sha(file)==row['fbx_sha256'],'Source changed')
                S.require(sub.import_lod(mesh,row['lod'],str(file))==row['lod'],'Authored LOD import failed')
                settings=sub.get_lod_build_settings(mesh,row['lod'])
                settings.generate_lightmap_u_vs=False;settings.recompute_normals=False;settings.recompute_tangents=False;settings.use_full_precision_u_vs=True
                sub.set_lod_build_settings(mesh,row['lod'],settings)
            for lod in range(4):
                for section in range(mesh.get_num_sections(lod)):
                    sub.set_lod_material_slot(mesh,0,lod,section);sub.enable_section_collision(mesh,False,lod,section)
            mesh.set_editor_property('static_materials',original.get_editor_property('static_materials'))
            S.require(sub.set_lod_screen_sizes(mesh,inspected['original_screens']),'Original LOD screens required')
            allocation=S.read(ROOT/'gates/cliff-lightmap-lods/allocation.json');mesh.set_editor_property('light_map_resolution',allocation['base_resolution_required']);mesh.set_editor_property('light_map_coordinate_index',2)
        if mode!='INSPECT':
            facts=C.facts(mesh);S.require(facts['triangles']==[75451,37725,18861,7545] and facts['uv_channels']==[3,3,3,3],'All LOD geometry/UV counts required')
            S.require(facts['lightmap_resolution']==8192 and facts['lightmap_channel']==2,'Declared allocation required')
            S.require(all(not x['generate_lightmap_u_vs'] and not x['recompute_normals'] and not x['recompute_tangents'] and x['use_full_precision_u_vs'] for x in facts['build']),'Source build contract differs')
            r['pilot']=facts
        if mode.startswith('READ_'):
            lod=int(mode[-1]);r.update(read_lod(mesh,lod,out,S,F));r['lod']=lod
        if mode=='SAVE':
            report=S.read(ROOT/'gates/cliff-lightmap-lods/native-integration.json');S.require(report['status']=='PASS' and len(report['lods'])==4,'All LOD host verification required')
            S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Explicit pilot save failed')
        after=O.observe(U,N);S.compare_world(after,world,N.C);current=A.packages()
        S.require(set(current)==set(pins) and all(current[k]==v for k,v in pins.items() if k!=PACKAGE),'Unrelated saved changes')
        if mode in ['INSPECT','IMPORT']:S.require(current==pins,'Import must remain unsaved')
        dirty=O.dirty_package_names(U);allowed={C.PATH} if mode.startswith('READ_') or mode=='IMPORT' else set();S.require(set(dirty)<=allowed,'Unexpected final dirt')
        F.world_file(out/'world-after.json.gz',after);r.update(result='CLIFF_LODS_'+mode+'_PASS',packages=current,actors=len(after['actors']),dirty=dirty)
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r)
    if mode=='CLOSE' and r['result'].endswith('_PASS'):U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    return json.dumps({k:v for k,v in r.items() if k!='packages'})

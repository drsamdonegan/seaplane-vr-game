"""Five-role mesh import and public readback; serial MCP preparation only."""
from pathlib import Path
import gzip,hashlib,importlib.util,json
import unreal as U

ROOT=Path(__file__).resolve().parents[2]
ROLES=['pine_tree_01_bark','pine_tree_01_trunk_b','pine_tree_01_twig','pine_tree_01_dead_branches','pine_tree_01_twig_cluster']

def require(v,message):
    if not v:raise RuntimeError(message)

def importer():
    spec=importlib.util.spec_from_file_location('_cluster_mesh_import',ROOT/'scripts/game/import_navigation_runtime.py')
    v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v);return v

def materials(p):
    mesh=U.load_asset(p['base_mesh']);require(isinstance(mesh,U.StaticMesh),'Base mesh missing')
    result={str(s.get_editor_property('imported_material_slot_name')):mesh.get_material(i) for i,s in enumerate(mesh.get_editor_property('static_materials'))}
    require(set(result)==set(ROLES[:4]),'Four existing native source roles required')
    result[ROLES[2]]=U.load_asset(p['near_leaves']);result[ROLES[4]]=U.load_asset(p['destination']+'/'+p['material_name'])
    require(all(isinstance(v,U.Material) for v in result.values()),'Complete near/far material mapping required')
    return result

def facts(p,m):
    mesh=U.load_asset(p['destination']+'/'+p['asset_name']);require(isinstance(mesh,U.StaticMesh) and mesh.get_num_lods()==4,'Four LOD mesh required')
    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);i=importer()
    slots=[str(s.get_editor_property('imported_material_slot_name')) for s in mesh.get_editor_property('static_materials')]
    require(len(slots)==5 and set(slots)==set(ROLES),'Five imported role names required: '+str(slots))
    want=materials(p);bound=i.common.mesh_bounds(mesh);collision=i.common.collision_facts(mesh)
    require(collision['simple_count']==0 and not mesh.get_editor_property('nanite_settings').get_editor_property('enabled'),'No generated collision/Nanite allowed')
    require(all(mesh.get_material(j)==want[name] for j,name in enumerate(slots)),'Wrong material binding')
    screens=list(sub.get_lod_screen_sizes(mesh));rows=[]
    for lod,row in enumerate(m['lods']):
        sections=[sub.get_lod_material_slot(mesh,lod,j) for j in range(mesh.get_num_sections(lod))]
        role_names=[slots[j] for j in sections];expected=[ROLES[j] for j,count in enumerate(row['triangles_by_role']) if count]
        require(sorted(role_names)==sorted(expected),'LOD sections differ: '+str((lod,role_names,expected)))
        build=sub.get_lod_build_settings(mesh,lod)
        settings={key:build.get_editor_property(key) for key in ['use_full_precision_u_vs','recompute_normals','recompute_tangents','generate_lightmap_u_vs']}
        require(settings==dict(use_full_precision_u_vs=True,recompute_normals=False,recompute_tangents=False,generate_lightmap_u_vs=False),'Build settings differ')
        require(mesh.get_num_triangles(lod)==row['triangles'] and sub.get_num_uv_channels(mesh,lod)==2,'LOD triangles/UV channels differ')
        require(abs(screens[lod]-p['lod_screens'][lod])<1e-6,'Manual screen threshold differs')
        require(all(not sub.is_section_collision_enabled(mesh,lod,j) for j in range(len(sections))),'Section collision enabled')
        rows.append(dict(lod=lod,triangles=mesh.get_num_triangles(lod),uv_channels=2,sections=sections,role_names=role_names,screen_size=screens[lod],build=settings))
    for side,key,fn in [(0,'min_cm',min),(1,'max_cm',max)]:
        wanted=[fn(row['bounds_unreal_cm'][side][k] for row in m['lods']) for k in range(3)]
        require(max(abs(a-b) for a,b in zip(wanted,bound[key]))<.06,'All-LOD bounds differ')
    return dict(mesh=mesh.get_path_name(),slots=slots,materials={n:want[n].get_path_name() for n in ROLES},lods=rows,bounds=bound,collision=collision)

def build(p,m):
    target=p['destination']+'/'+p['asset_name'];require(not U.EditorAssetLibrary.does_asset_exist(target),'Inspect partial mesh before retry')
    mapping=materials(p);source=ROOT/p['source_directory'];i=importer();i.common.DEST=p['destination'];i.common.enable_interchange_fbx()
    override,settings=i.pipeline(source/(p['asset_name']+'.fbx'))
    task=U.AssetImportTask();task.filename=str(source/(p['asset_name']+'.fbx'));task.destination_path=p['destination'];task.destination_name=p['asset_name']
    task.automated=True;task.save=False;task.replace_existing=False;task.options=override
    U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
    require(len(task.imported_object_paths)==1,'One static mesh expected')
    mesh=U.load_asset(task.imported_object_paths[0]);require(isinstance(mesh,U.StaticMesh) and mesh.get_path_name().split('.')[0]==target,'Unexpected mesh identity')
    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    for row in m['lods'][1:]:require(sub.import_lod(mesh,row['lod'],str(source/(row['name']+'.fbx')))==row['lod'],'Custom LOD import failed')
    slots=[str(s.get_editor_property('imported_material_slot_name')) for s in mesh.get_editor_property('static_materials')]
    require(len(slots)==5 and set(slots)==set(ROLES),'Imported slot identities differ: '+str(slots))
    for j,name in enumerate(slots):mesh.set_material(j,mapping[name])
    for lod in range(4):
        for j in range(mesh.get_num_sections(lod)):sub.enable_section_collision(mesh,False,lod,j)
        settings_lod=sub.get_lod_build_settings(mesh,lod)
        for k,v in dict(use_full_precision_u_vs=True,recompute_normals=False,recompute_tangents=False,generate_lightmap_u_vs=False).items():settings_lod.set_editor_property(k,v)
        sub.set_lod_build_settings(mesh,lod,settings_lod)
    require(sub.set_lod_screen_sizes(mesh,p['lod_screens']),'Manual LOD thresholds failed')
    mesh.set_editor_property('negative_bounds_extension',U.Vector());mesh.set_editor_property('positive_bounds_extension',U.Vector())
    b=i.common.mesh_bounds(mesh);lo=[min(r['bounds_unreal_cm'][0][k] for r in m['lods']) for k in range(3)];hi=[max(r['bounds_unreal_cm'][1][k] for r in m['lods']) for k in range(3)]
    mesh.set_editor_property('negative_bounds_extension',U.Vector(*[max(0,a-v) for a,v in zip(b['min_cm'],lo)]))
    mesh.set_editor_property('positive_bounds_extension',U.Vector(*[max(0,a-v) for a,v in zip(hi,b['max_cm'])]))
    require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Explicit mesh save failed')
    return dict(pipeline=settings,facts=facts(p,m))

def readback(p,m,lod,out):
    f=facts(p,m);mesh=U.load_asset(f['mesh']);d=mesh.get_static_mesh_description(lod);require(d,'MeshDescription missing')
    triangles=[];groups=[]
    for idx in range(d.get_triangle_count()):
        t=U.TriangleID();t.set_editor_property('id_value',idx);require(d.is_triangle_valid(t),'Sparse source triangle ID')
        group=d.get_triangle_polygon_group(t).get_editor_property('id_value');groups.append(group)
        values=[]
        for corner in d.get_triangle_vertex_instances(t):
            v=d.get_vertex_position(d.get_vertex_instance_vertex(corner));uv0=d.get_vertex_instance_uv(corner,0);uv1=d.get_vertex_instance_uv(corner,1)
            values.append([v.x,v.y,v.z,uv0.x,uv0.y,uv1.x,uv1.y])
        triangles.append(values)
    require(len(triangles)==m['lods'][lod]['triangles'],'Source triangle count differs')
    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);sections=[]
    for j in range(mesh.get_num_sections(lod)):
        v,indices,n,uv,tangents=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,j)
        require(len(v)==len(n)==len(uv) and len(indices)%3==0,'Incomplete render buffers')
        sections.append(dict(slot=sub.get_lod_material_slot(mesh,lod,j),indices=list(indices),vertices=[[a.x,a.y,a.z,b.x,b.y,b.z,c.x,c.y] for a,b,c in zip(v,n,uv)]))
    require(sum(len(s['indices'])//3 for s in sections)==len(triangles),'Rendered triangle counts differ')
    package=ROOT/'unreal/SeaplaneVR/Content'/p['destination'].removeprefix('/Game/')/(p['asset_name']+'.uasset')
    digest=hashlib.sha256(package.read_bytes()).hexdigest();path=out/('native-readback-lod'+str(lod)+'.json.gz')
    payload=dict(schema='pine-cluster-public-readback-v1',mesh=f['mesh'],mesh_package_sha256=digest,lod=lod,slots=f['slots'],source_triangles=triangles,source_groups=groups,render_sections=sections,
        scope='MeshDescription positions/UV0/UV1 and public render positions/normals/UV0; rendered UV1, tangents and material appearance remain unverified.')
    with gzip.open(path,'wt',encoding='utf-8',compresslevel=4) as stream:json.dump(payload,stream,separators=(',',':'))
    return dict(path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),triangles=len(triangles),mesh_package_sha256=digest)

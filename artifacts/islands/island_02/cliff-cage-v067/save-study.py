"""Save/reopen a complete candidate source, with measured roots and new surface roles.

This is an authoring checkpoint, not a runtime promotion or final visual acceptance.
"""
from pathlib import Path
import bpy,numpy as np,json,runpy,time,os,traceback,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree

H=Path(__file__).parent
R=Path('C:/Users/User/Desktop/seaplane-vr-game')
SOURCE=H.with_name('cliff-cage-v063')/'DriftwoodCove_CliffCage.blend'
TARGET=H/'DriftwoodCove_ContinuousStudy.blend'

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def write(name,value):(H/name).write_text(json.dumps(value,indent=2)+'\n')

def plant_snapshot(signature):
    data={};rows={}
    for o in bpy.data.objects:
        if not o.name.startswith('Island02_Tree_'):continue
        key=o.data.name
        if key not in data:
            s=signature(o);s.pop('matrix');data[key]=s
        rows[o.name]=dict(data_name=key,geometry=data[key],matrix=[list(r) for r in o.matrix_world],placement_id=o.get('island02_placement_id'),native_prototype=o.get('native_prototype'))
    return json.loads(json.dumps(rows))

def run():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==SOURCE.resolve()
    assert not TARGET.exists() and not (H/'source-manifest.json').exists()
    q=json.loads((H/'config.json').read_text());assert sha(SOURCE)==q['source_sha256']
    checked=json.loads((H/'rooted2-geometry-review.json').read_text());assert checked['result']=='RAW67_GEOMETRY_PASS_PENDING_SUPPORT_AND_SCOPE' and checked['same_xy_supported']==822
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));signature=G['signature'];arr=G['array']
    before=plant_snapshot(signature);assert len(before)==822 and len(bpy.data.objects)==840
    oldterrain=[o for o in bpy.data.objects if o.name.startswith('SM_Island02_')]
    assert {o.name for o in oldterrain}=={r['name'] for r in json.loads((H.with_name('cliff-cage-v065')/'source-face-ranges.json').read_text())['records']}
    started=time.monotonic();report=dict(pid=os.getpid(),source_saved=False,native_accepted=False,production_promoted=False,full_AAA_complete=False)
    try:
        d=np.load(H/'rooted2-exterior.npz');v=d['vertices'];f=d['triangles'];mapped=np.load(H/'materials-uv.npz');material_report=json.loads((H/'material-map-review.json').read_text());slots=material_report['material_slots']
        mesh=bpy.data.meshes.new('SM_Island02_Continuous67');mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update()
        for name in slots:mesh.materials.append(bpy.data.materials[name])
        mesh.polygons.foreach_set('material_index',mapped['material_indices'])
        mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',mapped['corner_uv'].ravel())
        normals=runpy.run_path(str(H.with_name('cliff-cage-v064')/'scan-beds-study.py'))['proto_normals'](v,f)
        mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',normals.ravel())
        mesh.polygons.foreach_set('use_smooth',np.ones(len(f),bool));mesh.update();del normals
        obj=bpy.data.objects.new(mesh.name,mesh);bpy.context.scene.collection.objects.link(obj)
        obj['island02_revision']='continuous-study-67';obj['native_qualified']=False
        for o in oldterrain:
            oldmesh=o.data;bpy.data.objects.remove(o,do_unlink=True)
            if oldmesh.users==0:bpy.data.meshes.remove(oldmesh)
        bpy.context.view_layer.update();assert len(bpy.data.objects)==823
        tree=BVHTree.FromPolygons([Vector(p) for p in v],f.tolist(),all_triangles=True)
        canopy=json.loads((H.with_name('canopy-v026')/'authoring-config.json').read_text());criteria=canopy['distribution'];controls=[]
        def ground(x,y):
            hit,n,face,dist=tree.ray_cast(Vector((x,y,110)),Vector((0,0,-1)),150)
            assert hit is not None
            return float(hit.z),float(n.z),int(face)
        for name,row in before.items():
            o=bpy.data.objects[name];assert o.parent is None;x,y,z=o.location;hit=ground(x,y)
            feet=[ground(x+a,y+b) for a,b in [(.3,0),(-.3,0),(0,.3),(0,-.3)]];relief=max(p[0] for p in feet)-min(p[0] for p in feet)
            assert hit[0]>=criteria['minimum_height_m'] and hit[1]>=criteria['minimum_normal_z'] and relief<=criteria['maximum_root_relief_m'],(name,hit,relief)
            o.location.z=float(np.float32(hit[0]-criteria['root_sink_m']));controls.append(dict(name=name,location_blender_m=list(o.location),ground_z_m=hit[0],normal_z=hit[1],root_relief_m=relief,z_change_m=float(o.location.z-z),face=hit[2]))
        bpy.context.view_layer.update()
        for row in controls:
            o=bpy.data.objects[row['name']];world=np.array([list(o.matrix_world@Vector(corner)) for corner in o.bound_box]);native=world*[1,-1,1];lo=native.min(0);hi=native.max(0)
            assert not any(np.all(lo<=p['high']) and np.all(hi>=p['low']) for p in canopy['protected_prisms_m']),row['name']
            row['bounds_native_m']=[lo.tolist(),hi.tolist()]
        after=plant_snapshot(signature)
        for name,old in before.items():
            new=after[name];assert all(old[k]==new[k] for k in ['data_name','geometry','placement_id','native_prototype'])
            a=np.array(old['matrix']);b=np.array(new['matrix']);a[2,3]=b[2,3];assert np.array_equal(a,b),name
        assert all(abs(r['ground_z_m']-r['location_blender_m'][2]-criteria['root_sink_m'])<.0001 for r in controls)
        terrain_signature=signature(obj);write('source-save-progress.json',dict(pid=os.getpid(),stage='save_candidate',objects=823,plants=822,elapsed=time.monotonic()-started))
        bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
        bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True);report['source_saved']=True
        bpy.ops.wm.open_mainfile(filepath=str(TARGET),use_scripts=False,load_ui=False)
        assert not bpy.data.is_dirty and len(bpy.data.objects)==823
        assert signature(bpy.data.objects['SM_Island02_Continuous67'])==terrain_signature
        assert plant_snapshot(signature)==after
        report.update(result='SOURCE67_CANDIDATE_SAVED_REOPENED',source=str(TARGET),source_sha256=sha(TARGET),parent63_sha256=q['source_sha256'],objects=823,plants=822,terrain_triangles=len(f),all822_roots_pass=True,all_original_plant_xy_yaw_scale_and_meshes_exact=True,changed_height_count=sum(abs(x['z_change_m'])>=.0001 for x in controls),maximum_root_height_change_m=max(abs(x['z_change_m']) for x in controls),protected_prisms_pass=True,source_save_reopen_exact=True,material_slots=slots,source_geometry_variant='rooted2',normal_method='Prototype14degree-clamped angle-weighted normals; final fan/native check pending',native_scope_pending=['arch and route clearance','jetty and shore contacts','material/UV appearance and seams','normal/export fidelity','performance and memory','package/motion/user review'])
        write('source-readback.json',dict(terrain_signature=terrain_signature,plant_signatures=after,root_controls=controls))
    except Exception:report.update(result='SOURCE67_CANDIDATE_SAVE_ERROR',error=traceback.format_exc());raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and sha(SOURCE)==q['source_sha256'];report.update(parent63_restored_clean=True,elapsed=time.monotonic()-started);write('source-manifest.json',report)
    return report

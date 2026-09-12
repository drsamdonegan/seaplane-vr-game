"""Read current visible cliff triangles for camera-ray ownership, without scene edits."""
from pathlib import Path
import array,gzip,json,os,traceback
import unreal as U

def main(B,run_id):
    A,S,N,O,F=B.A,B.S,B.N,B.O,B.F
    root=Path(__file__).resolve().parents[2]
    out=root/'gates/environment-art-next/native'/run_id
    S.require(run_id=='cliff68-render-ownership-1' and not out.exists(),'Fresh fixed read-only probe')
    out.mkdir(parents=True)
    base=root/'gates/environment-art-next/native/cliff-cost1-fresh-close-1'
    baseline=json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()))
    pins=S.read(base/'result.json')['packages']
    before=O.observe(U,N);S.compare_world(before,baseline,N.C)
    S.require(A.packages()==pins and not O.dirty_package_names(U),'Current saved world unchanged')
    r=dict(result='FAIL',pid=os.getpid(),meshes=[],scope='LOD0 visible cliff triangles and transforms; camera rays are computed separately, not collision acceptance')
    try:
        for actor_id in [127,128,227,239,353,354,355,357,359,360,361]:
            actor=U.load_object(None,S.MAP+'.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_'+str(actor_id))
            S.require(actor is not None,'Known current cliff actor')
            c=actor.static_mesh_component;mesh=c.static_mesh
            S.require(c.is_visible() and not c.hidden_in_game and c.get_editor_property('render_in_main_pass'),'Visible cliff only')
            row=dict(actor=actor.get_path_name(),label=actor.get_actor_label(),mesh=mesh.get_path_name(),component=c.get_path_name(),world_transform=before['actors'][actor.get_path_name()]['components'][c.get_path_name()]['world_transform'],sections=[])
            for section in range(mesh.get_num_sections(0)):
                vertices,indices,*_=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section)
                positions=array.array('f',(v for p in vertices for v in [p.x,p.y,p.z]));triangles=array.array('I',indices)
                S.require(positions.itemsize==4 and triangles.itemsize==4,'32-bit native transport')
                stem=str(actor_id)+'-'+str(section)
                (out/(stem+'-positions.bin')).write_bytes(positions.tobytes());(out/(stem+'-indices.bin')).write_bytes(triangles.tobytes())
                row['sections'].append(dict(stem=stem,vertices=len(vertices),triangles=len(indices)//3))
            r['meshes'].append(row)
        S.compare_world(O.observe(U,N),before,N.C);S.require(A.packages()==pins and not O.dirty_package_names(U),'Read-only preservation')
        r['result']='CLIFF_RENDER_OWNERSHIP_EXPORT_PASS'
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Probe failed'))
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=os.getpid()))

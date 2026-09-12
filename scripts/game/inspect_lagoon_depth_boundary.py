"""Read actual seabed render triangles beneath the hard colour edge at the pier."""
from pathlib import Path
import gzip,json,os
import unreal as U


def main(B,run_id):
    S,F=B.S,B.F;p=S.read(B.ROOT/'scripts/game/water_wavelets_finish.json')
    S.require(p['stage']=='SAVED' and run_id=='lagoon-depth-boundary-inspect-1','Saved reviewed water before inspecting its depth edge')
    baseline=json.loads(gzip.decompress((B.ROOT/p['baseline']/'world-after.json.gz').read_bytes()))
    before=B.verify(p,baseline);packages=B.A.packages()
    S.require(packages==p['saved_packages'] and not B.O.dirty_package_names(U),'Exact saved scene')
    actors=B.N.actors(U)[0];rows=[]
    expected={216:'/LightmapPilot_V1/SM_NAV_Beach.',219:'/LagoonCompact_V1/SM_LM_Flat_DeepSeabed.',230:'/FlatLighting_V1/SM_LM_Flat_LagoonFloor.',237:'/FlatLighting_V1/SM_LM_Flat_OuterShelf.'}
    for index,fragment in expected.items():
        a=actors[S.MAP+'.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_'+str(index)];c=a.static_mesh_component;mesh=c.static_mesh
        facts=before['actors'][a.get_path_name()]['components'][c.get_path_name()]
        S.require(fragment in mesh.get_path_name() and facts['observable_render_eligible'],'Inspected visible substrate owner')
        transform=c.get_world_transform();sections=[]
        for section in range(mesh.get_num_sections(0)):
            vertices,indices,normals,uv,tangents=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section)
            points=[transform.transform_location(v) for v in vertices]
            sections.append(dict(vertices_cm=[[v.x,v.y,v.z] for v in points],indices=list(indices)))
        rows.append(dict(actor=a.get_path_name(),component=c.get_path_name(),mesh=mesh.get_path_name(),materials=facts['materials'],sections=sections))
    out=Path(p['native_evidence_storage_root'])/run_id;S.require(not out.exists(),'Fresh depth inspection');out.mkdir()
    F.world_file(out/'seabed.json.gz',rows);F.world_file(out/'world-after.json.gz',before)
    S.compare_world(B.verify(p,baseline),before,B.N.C);S.require(B.A.packages()==packages and not B.O.dirty_package_names(U),'Read-only geometry inspection')
    result=dict(result='LAGOON_DEPTH_BOUNDARY_INSPECTION_PASS',pid=os.getpid(),packages=packages,meshes=[dict(actor=r['actor'],mesh=r['mesh'],triangles=sum(len(s['indices'])//3 for s in r['sections'])) for r in rows],scope='Actual visible LOD0 seabed triangles in world centimetres, for independent depth-edge intersections. No geometry, collision, water or lighting edits.')
    F.write(out/'result.json',result);return json.dumps(dict(result=result['result'],receipt=str(out/'result.json')))

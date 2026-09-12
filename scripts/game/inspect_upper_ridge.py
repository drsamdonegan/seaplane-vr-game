"""Inspect exposed original ridge geometry and its current rock/litter graphs."""
from pathlib import Path
import array,gzip,json,os
import unreal as U

def main(B,run_id):
    S,F=B.S,B.F;root=Path(__file__).resolve().parents[2]
    S.require(run_id=='cliff73-ridge-inspect-1','Fixed read-only upper-ridge inspection')
    baseline=Path('D:/SeaplaneVR-Authoring/environment-gates/native/cliff73-baseline-audit-1')
    world=json.loads(gzip.decompress((baseline/'world-after.json.gz').read_bytes()));pins=S.read(baseline/'result.json')['packages']
    S.compare_world(B.O.observe(U,B.N),world,B.N.C);S.require(B.A.packages()==pins and not B.O.dirty_package_names(U),'Exact current saved scene')
    out=baseline.parent/run_id;S.require(not out.exists(),'Fresh upper-ridge evidence');out.mkdir();rows=[]
    for i in [141,142,143,144,145,241,250,251,252,253,254]:
        a=U.load_object(None,S.MAP+'.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_'+str(i));c=a.static_mesh_component;mesh=c.static_mesh
        facts=world['actors'][a.get_path_name()]['components'][c.get_path_name()]
        S.require(facts['observable_render_eligible'] and 'RearRidge' in mesh.get_name() and facts['materials']==['/Game/SeaplaneVR/Environment/ForestFloor_V1/MI_ForestFloor.MI_ForestFloor'],'Inspected exposed ridge owner')
        row=dict(actor=a.get_path_name(),mesh=mesh.get_path_name(),world_transform=facts['world_transform'],materials=facts['materials'],sections=[])
        for section in range(mesh.get_num_sections(0)):
            verts,indices,*_=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section)
            pos=array.array('f',(v for p in verts for v in [p.x,p.y,p.z]));ids=array.array('I',indices);S.require(pos.itemsize==4 and ids.itemsize==4,'32-bit native geometry')
            stem=f'{i}-{section}';(out/(stem+'-positions.bin')).write_bytes(pos.tobytes());(out/(stem+'-indices.bin')).write_bytes(ids.tobytes())
            row['sections'].append(dict(stem=stem,vertices=len(verts),triangles=len(indices)//3))
        rows.append(row)
    reader=F.module('_upper_ridge_graph','probe_production_water.py');reader.NODE_PROPERTIES['MaterialExpressionCustom']=('description','code');reader.OUTPUTS+=('MP_EMISSIVE_COLOR',)
    graphs={};errors=[]
    for path in ['/Game/SeaplaneVR/Environment/ForestFloor_V1/MI_ForestFloor','/Game/SeaplaneVR/Environment/CliffMaterialCost_V1/MI_PlateauLimestone','/Game/SeaplaneVR/Environment/CliffMaterialCost_V1/MI_CliffFront']:
        mi=U.load_asset(path);graphs[path]=reader.graph(U,mi.get_editor_property('parent'),errors)
    S.require(not errors,'Exposed material graph inspection: '+str(errors))
    S.compare_world(B.O.observe(U,B.N),world,B.N.C);S.require(B.A.packages()==pins and not B.O.dirty_package_names(U),'Read-only inspection preserved saved scene')
    result=dict(result='UPPER_RIDGE_INSPECTION_PASS',pid=os.getpid(),meshes=rows,graphs=graphs,scope='Eleven original ridge render meshes and current material graphs, read-only; subsequent camera intersections identify exposed upper strips.')
    F.write(out/'result.json',result);return json.dumps(dict(result=result['result'],receipt=str(out/'result.json')))

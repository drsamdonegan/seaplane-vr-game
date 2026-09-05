"""Engine-free exact FBX/preservation controls for the separately exported visual replacements."""
from pathlib import Path
import copy, hashlib, importlib.util, json, sys
import numpy as np

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'scripts/aircraft'))
import verify_secondary_fbx as H
NAMES={'Stick','Throttle','Panel','CockpitWell','Seat'}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def require(v,msg):
    if not v:raise AssertionError(msg)

def parse(path):
    root,version=H._parser().parse(str(path));objects=H._child(root,'Objects').elems
    models=[o for o in objects if o.id==b'Model'];geometries=[o for o in objects if o.id==b'Geometry']
    require(len(models)==len(geometries)==1,'One visual Model/Geometry only')
    model=models[0];g=geometries[0];name=H._name(model);require(H._name(g)==name,'Canonical Model/Geometry identity')
    links=[o.props for o in H._child(root,'Connections').elems if o.id==b'C' and o.props[0]==b'OO']
    require([d for _,s,d in links if s==g.props[0]]==[model.props[0]],'One geometry parent')
    require([d for _,s,d in links if s==model.props[0]]==[0],'No hidden root transform')
    props=H._properties(model)
    for key,default in H.TRANSFORMS.items():require(np.allclose(props.get(key,default),default,rtol=0,atol=1e-7),'Identity '+key)
    vertices=np.array(H._child(g,'Vertices').props[0]).reshape(-1,3)
    raw=np.array(H._child(g,'PolygonVertexIndex').props[0]);require(len(raw)%3==0,'Triangulated stream')
    require((raw.reshape(-1,3)[:,:2]>=0).all() and (raw.reshape(-1,3)[:,2]<0).all(),'Exactly three indices per polygon')
    triangles=np.where(raw<0,-raw-1,raw).reshape(-1,3)
    normals=H._child(g,'LayerElementNormal');mapping=H._child(normals,'MappingInformationType').props[0]
    require(mapping==b'ByPolygonVertex','Per-corner normal mapping')
    normal=np.array(H._child(normals,'Normals').props[0]).reshape(-1,3)
    ref=H._child(normals,'ReferenceInformationType').props[0]
    if ref==b'IndexToDirect':normal=normal[np.array(H._child(normals,'NormalsIndex').props[0])]
    else:require(ref==b'Direct','Known normal indexing')
    materials=[o for o in objects if o.id==b'Material'];byid={m.props[0]:H._name(m) for m in materials}
    slots=[byid[s] for _,s,d in links if d==model.props[0] and s in byid]
    mat_layer=H._child(g,'LayerElementMaterial');require(mat_layer is not None,'Material binding')
    mat=np.array(H._child(mat_layer,'Materials').props[0]);mapping=H._child(mat_layer,'MappingInformationType').props[0]
    if mapping==b'AllSame':mat=np.repeat(mat[0],len(triangles))
    else:require(mapping==b'ByPolygon','Known material mapping')
    globals=H._properties(H._child(root,'GlobalSettings'))
    return {'name':name,'vertices_cm':vertices,'triangles':triangles,'corner_normals':normal,'material_indices':mat,'material_slots':slots,
        'units_cm':globals['UnitScaleFactor'][0],'axes':{k:globals[k][0] for k in ('UpAxis','UpAxisSign','FrontAxis','FrontAxisSign','CoordAxis','CoordAxisSign')},'version':version,
        'uv_layers':len([e for e in g.elems if e.id==b'LayerElementUV'])}

def validate(actual,row,expected):
    require(actual['name']==row['part'],'Exact part name')
    require(abs(actual['units_cm']-1)<1e-6,'Centimetre metadata')
    # Exact axis metadata from the same installed exporter/retained boarding FBX.
    require(actual['axes']=={'UpAxis':2,'UpAxisSign':1,'FrontAxis':0,'FrontAxisSign':-1,'CoordAxis':1,'CoordAxisSign':-1},'Source FBX axes')
    for key in ('vertices_cm','corner_normals'):
        require(np.isfinite(actual[key]).all(),'Finite '+key)
        require(actual[key].shape==expected[key].shape,'Exact '+key+' shape')
    require(np.allclose(actual['vertices_cm'],expected['vertices_cm'],rtol=0,atol=.0001),'Saved local vertices')
    require(np.array_equal(actual['triangles'],expected['triangles']),'Saved triangle winding/topology')
    require(np.array_equal(actual['material_indices'],expected['material_indices']),'Per-triangle material binding')
    require(actual['material_slots']==row['material_slots'],'Exact named material slots')
    require(actual['uv_layers']==0,'Declared zero UV layers')
    lengths=np.linalg.norm(actual['corner_normals'],axis=1);require(np.all(abs(lengths-1)<1e-5),'Unit normals')
    normalized=actual['corner_normals']/lengths[:,None]
    wanted=expected['corner_normals']/np.linalg.norm(expected['corner_normals'],axis=1)[:,None]
    angles=np.degrees(np.arccos(np.clip(np.sum(normalized*wanted,axis=1),-1,1)))
    require(angles.max()<.05,'Saved corner normal directions')
    require(len(actual['triangles'])==row['triangles'],'Exact triangle budget')
    require(len(set(actual['material_indices'].tolist()))==row['used_material_sections'],'Exact used material sections')
    return float(angles.max())

def preservation(before,after):
    require(set(before)==set(after),'Exact 79-object inventory')
    for name,row in before.items():
        for field in ('type','parent','matrix','properties'):require(after[name][field]==row[field],'Preserved '+name+' '+field)
        if name not in NAMES:require(after[name]==row,'Unselected '+name+' unchanged')
    require(len(before)==79,'Baseline identity count')
    require(after['BOARD_StickGrip']['matrix'][2][3]==73,'Frozen stick grip Z73cm')
    require(after['BOARD_ThrottleGrip']['matrix'][1][3]==45,'Frozen left throttle Y45cm')

def main(cycle='3'):
    out=HERE/('cycle-'+cycle);profile=json.loads((out/'exports.json').read_text());candidate=json.loads((out/'candidate.json').read_text())
    require(sha(out/'candidate.json')==profile['candidate_json_sha256'],'Candidate binding')
    require(sha(out/candidate['blend'])==candidate['blend_sha256']==profile['source_blend_sha256'],'Blend binding')
    require(sha(candidate['source_blend'])==candidate['source_blend_sha256'],'Frozen boarding source bytes')
    for name in ('author_cockpit.py','visual.json'):
        require(sha(HERE/'source-versions'/('cycle-'+cycle+'-'+name))==candidate['source_hashes'][name],'Selected source binding '+name)
    require(sha(ROOT/'scripts/aircraft/l1_cockpit.py')==candidate['source_hashes']['l1_cockpit.py'],'Primitive helper binding')
    require(np.allclose(candidate['metrics']['full_aircraft_bounds_source_cm'],[[-415,-525,-55],[410,525,330]],rtol=0,atol=.0001),'Frozen physical outer envelope')
    before=json.loads((out/'before.json').read_text());after=json.loads((out/'after.json').read_text());preservation(before,after)
    require({r['part'] for r in profile['exports']}==NAMES,'Exactly five visual replacements')
    reports=[];negatives=[]
    for row in profile['exports']:
        require(sha(out/row['file'])==row['sha256'],'FBX binding')
        require(sha(out/row['expected_arrays'])==row['expected_arrays_sha256'],'Export arrays binding')
        expected=dict(np.load(out/row['expected_arrays'],allow_pickle=False));actual=parse(out/row['file']);angle=validate(actual,row,expected)
        reports.append({'part':row['part'],'triangles':row['triangles'],'used_material_sections':row['used_material_sections'],
            'max_corner_normal_angle_deg':angle,'bounds_local_cm':[actual['vertices_cm'].min(0).tolist(),actual['vertices_cm'].max(0).tolist()],
            'vertices':len(actual['vertices_cm']),'allfinite':True,'source_fbx_sha256':row['sha256']})
        for mode in ('wrong_units','wrong_local_frame','swapped_material','wrong_name','reversed_normal','reversed_triangle'):
            bad=copy.deepcopy(actual)
            if mode=='wrong_units':bad['units_cm']=100
            elif mode=='wrong_local_frame':bad['vertices_cm'][:,2]+=15
            elif mode=='swapped_material':bad['material_indices'][0]=(bad['material_indices'][0]+1)%len(row['material_slots'])
            elif mode=='wrong_name':bad['name']+='__stale'
            elif mode=='reversed_normal':bad['corner_normals'][0]*=-1
            else:bad['triangles'][0]=bad['triangles'][0][::-1]
            try:validate(bad,row,expected)
            except AssertionError:negatives.append(row['part']+':'+mode)
            else:raise AssertionError('Accepted corrupt export '+mode)
    for name in ('BOARD_StickGrip','UCX_SM_S21_CockpitTraversal_00','Hull'):
        bad=copy.deepcopy(after);bad[name]['matrix'][0][3]+=.1
        try:preservation(before,bad)
        except AssertionError:negatives.append('changed_frozen_'+name)
        else:raise AssertionError('Accepted frozen-object mutation')
    report={'schema':1,'status':'PASS_PERSISTED_VISUAL_SOURCE_ONLY','acceptance_eligible':False,
        'exports_json_sha256':sha(out/'exports.json'),'collector_sha256':sha(__file__),'parts':reports,
        'preserved_objects':74,'all79_object_transforms_preserved':True,'negative_controls_rejected':negatives,
        'limits':['No Unreal import/material recreation/LOD/GPU/PSVR2 evidence','Static visual dials are illustrative; no live values or control binding claim']}
    path=out/'export-verification.json';require(not path.exists(),'Preserve prior verification');path.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'status':report['status'],'parts':reports,'negative_controls_rejected':len(negatives)},indent=2))
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else '3')

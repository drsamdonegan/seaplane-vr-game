"""Host-only FBX and native source/render correspondence for the canopy derivative."""
from pathlib import Path
import argparse,copy,hashlib,importlib.util,json,sys
import numpy as np
import verify_navigation_import as nav
import verify_foliage_pilot as material
import canopy_fbx as parser
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts/aircraft'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def load(p):
    with np.load(p,allow_pickle=False) as a:return {k:a[k].copy() for k in a.files}
def module(name,p):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def validate_fbx(a,e,row):
    assert a['model']==a['geometry']==row['prototype'],'identity'
    assert abs(a['unit_scale']-1)<1e-6 and a['axes']=={'UpAxis':2,'UpAxisSign':1,'FrontAxis':0,'FrontAxisSign':-1,'CoordAxis':1,'CoordAxisSign':-1},'units/axes'
    assert np.isfinite(a['vertices_cm']).all() and np.max(np.abs(a['vertices_cm']-e['vertices_cm']))<.00008,'positions'
    assert np.array_equal(a['faces'],e['faces']) and len(a['faces'])==row['triangles'],'oriented topology'
    assert a['material_slots']==row['material_slots'] and np.array_equal(a['material_indices'],e['material_indices']),'materials'
    assert a['uv_count']==a['color_count']==0,'channels'
    assert np.isfinite(a['corner_normals']).all() and a['corner_normals'].shape==e['corner_normals'].shape,'normal layout'
    assert np.max(np.abs(a['corner_normals']-e['corner_normals']))<.002,'actual serialized normal directions'
    assert np.max(np.abs(np.linalg.norm(a['corner_normals'],axis=1)-1))<.002,'unit normals'
    return {'position_error_cm':float(np.max(np.abs(a['vertices_cm']-e['vertices_cm']))),
            'normal_error':float(np.max(np.abs(a['corner_normals']-e['corner_normals'])))}
def exports():
    p=read(ROOT/'scripts/game/canopy_normals_profile.json');folder=ROOT/p['destination'];author=read(folder/'author.json')
    assert sha(ROOT/author['saved_blend'])==author['saved_blend_sha256']
    paths=sorted((folder/'export-1').glob('LOD*/*.json'));assert len(paths)==84
    output=folder/'export-verification.json';assert not output.exists();rows=[];controls=[]
    plan=read(ROOT/p['plan']);expected={(r['prototype'],l['lod']) for r in plan['prototypes'] for l in r['lods']}
    assert {(read(f)['prototype'],read(f)['lod']) for f in paths}==expected
    for path in paths:
        row=read(path);assert sha(ROOT/row['fbx'])==row['fbx_sha256'] and sha(ROOT/row['arrays'])==row['arrays_sha256']
        e=load(ROOT/row['arrays']);a=parser.parse(ROOT/row['fbx']);facts=validate_fbx(a,e,row)
        target=path.with_suffix('.serialized.npz');assert not target.exists()
        np.savez_compressed(target,**{k:a[k] for k in ('vertices_cm','faces','material_indices','corner_normals')})
        rows.append({**row,**facts,'serialized':target.relative_to(ROOT).as_posix(),'serialized_sha256':sha(target)})
        if not controls:
            changes=[('wrong_units',lambda x:x.update(unit_scale=100)),('wrong_identity',lambda x:x.update(model='OTHER')),
              ('wrong_axis',lambda x:x['axes'].update(CoordAxisSign=1)),('moved_vertex',lambda x:x['vertices_cm'].__setitem__((0,0),x['vertices_cm'][0,0]+1)),
              ('reversed_face',lambda x:x['faces'].__setitem__(0,x['faces'][0,::-1])),('material_swap',lambda x:x['material_indices'].__setitem__(0,(x['material_indices'][0]+1)%4)),
              ('flipped_unit_normal',lambda x:x['corner_normals'].__setitem__(0,-x['corner_normals'][0])),('extra_channel',lambda x:x.update(uv_count=1))]
            for label,change in changes:
                bad=copy.deepcopy(a);change(bad)
                try:validate_fbx(bad,e,row)
                except AssertionError:controls.append(label)
                else:raise AssertionError('Missed negative control '+label)
    r={'status':'PASS_SERIALIZED_EXPORTS','whole_game_acceptance':False,'author_sha256':sha(folder/'author.json'),
       'verifier_sha256':sha(__file__),'rows':rows,'negative_controls':controls};write(output,r)
    return {'status':r['status'],'files':len(rows),'controls':len(controls),'max_error':max(r['normal_error'] for r in rows)}
def native(receipt_path):
    receipt=read(receipt_path);assert receipt['result'] in ('IMPORT_VERIFIED','AUDIT_VERIFIED')
    p=read(ROOT/'scripts/game/canopy_normals_profile.json');ex=read(ROOT/p['destination']/'export-verification.json')
    assert receipt['exports_sha256']==sha(ROOT/p['destination']/'export-verification.json')
    for f,h in receipt['sources'].items():assert sha(ROOT/f)==h,'Changed native/import source '+f
    rows=[]
    for name,mesh in receipt['meshes'].items():
      assert sha(ROOT/mesh['package'])==mesh['package_sha256']
      assert len(mesh['readbacks'])==4
      for lod,facts in enumerate(mesh['readbacks']):
        row=next(r for r in ex['rows'] if r['prototype']==name and r['lod']==lod)
        assert facts['ok'] and facts['lod']==lod and facts['role']=='normals_derivative'
        assert facts['mesh']=='/Game/SeaplaneVR/Island/CanopyNormals_V1/'+name+'.'+name
        for k in ('file','material_file'):assert sha(facts[k])==facts[k+'_sha256']
        assert sha(ROOT/row['serialized'])==row['serialized_sha256'];data=load(ROOT/row['serialized'])
        adapted={'verts':data['vertices_cm']/100,'faces':data['faces'],'loop_vertices':data['faces'].reshape(-1)}
        streams=nav.read_binary(facts['file'])
        a,b,names=material.read_membership(facts['material_file'],facts['source_triangles'],facts['render_triangles'],facts['material_slots'])
        stages=[]
        for stage,(actual,uvs),indices in zip(('source','render'),streams,(a,b)):
            stages.append({**nav.compare(adapted,actual,uvs,stage,0,data['corner_normals']),
              **material.compare_membership(data,actual,indices,names,row['material_slots']),'stage':stage})
        rows.append({'prototype':name,'lod':lod,'stages':stages})
    output=Path(receipt_path).with_name('host-verification.json');assert not output.exists()
    result={'status':'PASS_NATIVE_CORRESPONDENCE','receipt_sha256':sha(receipt_path),'verifier_sha256':sha(__file__),
      'meshes':len(receipt['meshes']),'lods':len(rows),'rows':rows,'whole_game_acceptance':False};write(output,result)
    return {k:result[k] for k in ('status','meshes','lods')}
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--receipt',type=Path);args=a.parse_args()
    print(json.dumps(native(args.receipt) if args.receipt else exports()))

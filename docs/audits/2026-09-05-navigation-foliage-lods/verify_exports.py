"""Independent binary-FBX verification with actual serialized normal handoff."""
from pathlib import Path
import copy,hashlib,json,sys
import numpy as np
HERE=Path(__file__).resolve().parent;OUT=HERE/'cycle-2';ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'scripts/aircraft'));import verify_secondary_fbx as H
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def parse(path):
    root,version=H._parser().parse(str(path));objects=H._child(root,'Objects').elems;models=[o for o in objects if o.id==b'Model'];geometries=[o for o in objects if o.id==b'Geometry'];assert len(models)==len(geometries)==1
    model,g=models[0],geometries[0];connections=[c.props for c in H._child(root,'Connections').elems if c.id==b'C' and c.props[0]==b'OO']
    assert [dst for _,src,dst in connections if src==g.props[0]]==[model.props[0]] and [dst for _,src,dst in connections if src==model.props[0]]==[0]
    props=H._properties(model)
    for key,default in H.TRANSFORMS.items():assert np.allclose(props.get(key,default),default,rtol=0,atol=1e-7),key
    v=np.array(H._child(g,'Vertices').props[0]).reshape(-1,3);raw=np.array(H._child(g,'PolygonVertexIndex').props[0]);assert len(raw)%3==0
    stream=raw.reshape(-1,3);assert (stream[:,:2]>=0).all() and (stream[:,2]<0).all();f=np.where(stream<0,-stream-1,stream)
    byid={o.props[0]:H._name(o) for o in objects if o.id==b'Material'};materials=[byid[src] for _,src,dst in connections if src in byid and dst==model.props[0]]
    layer=H._child(g,'LayerElementMaterial');assert H._child(layer,'MappingInformationType').props[0] in (b'ByPolygon',b'AllSame');mi=np.array(H._child(layer,'Materials').props[0])
    if len(mi)==1:mi=np.repeat(mi,len(f))
    layer=H._child(g,'LayerElementNormal');normal=np.array(H._child(layer,'Normals').props[0]).reshape(-1,3);assert H._child(layer,'MappingInformationType').props[0]==b'ByPolygonVertex'
    reference=H._child(layer,'ReferenceInformationType').props[0]
    if reference==b'IndexToDirect':normal=normal[np.array(H._child(layer,'NormalsIndex').props[0])]
    else:assert reference==b'Direct'
    gp=H._properties(H._child(root,'GlobalSettings'))
    return {'model':H._name(model),'geometry':H._name(g),'vertices_cm':v,'faces':f,'material_slots':materials,'material_indices':mi,'corner_normals':normal,
        'uv_count':sum(o.id==b'LayerElementUV' for o in g.elems),'color_count':sum(o.id==b'LayerElementColor' for o in g.elems),
        'unit_scale':gp['UnitScaleFactor'][0],'axes':{k:gp[k][0] for k in ('UpAxis','UpAxisSign','FrontAxis','FrontAxisSign','CoordAxis','CoordAxisSign')},'version':version}
def validate(actual,row,expected):
    assert actual['model']==actual['geometry']==row['prototype'],'canonical identities'
    assert abs(actual['unit_scale']-1)<1e-6 and actual['axes']=={'UpAxis':2,'UpAxisSign':1,'FrontAxis':0,'FrontAxisSign':-1,'CoordAxis':1,'CoordAxisSign':-1},'axes/units'
    v,f=actual['vertices_cm'],actual['faces'];assert v.shape==expected['vertices'].shape and np.isfinite(v).all() and np.allclose(v,expected['vertices'].astype(float)*100,rtol=0,atol=.00008),'vertices/units'
    assert np.array_equal(f,expected['faces']) and len(f)==row['triangles'],'triangle topology'
    assert actual['material_slots']==row['material_slots'] and np.array_equal(actual['material_indices'],expected['material_indices']),'named polygon materials'
    assert actual['uv_count']==actual['color_count']==0,'unexpected channels'
    assert actual['corner_normals'].shape==(len(f)*3,3) and np.isfinite(actual['corner_normals']).all() and np.allclose(np.linalg.norm(actual['corner_normals'],axis=1),1,atol=.002),'normals'
    areas=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1);assert (areas>1e-8).all(),'zero-area FBX triangle'
    return {'triangle_count':len(f),'max_position_error_cm':float(np.abs(v-expected['vertices'].astype(float)*100).max()),'min_double_area_cm2':float(areas.min()),
        'bounds_unreal_cm':[[float(v[:,0].min()),float(-v[:,1].max()),float(v[:,2].min())],[float(v[:,0].max()),float(-v[:,1].min()),float(v[:,2].max())]],
        'used_material_sections':len(set(actual['material_indices'])),'normal_count':len(actual['corner_normals'])}
def main():
    saved=json.loads((OUT/'saved-readback.json').read_text());assert sha(OUT/saved['blend'])==saved['blend_sha256'];entries=sorted((OUT/'exports').glob('*.json'));assert len(entries)==63
    folder=OUT/'serialized';assert not folder.exists() or not any(folder.iterdir());folder.mkdir(exist_ok=True);rows=[];negative=[]
    for index,path in enumerate(entries):
        row=json.loads(path.read_text());assert sha(OUT/row['fbx'])==row['fbx_sha256'] and sha(OUT/row['array_file'])==row['array_sha256'];expected=np.load(OUT/row['array_file']);actual=parse(OUT/row['fbx']);facts=validate(actual,row,expected)
        out=folder/(row['object']+'.npz');np.savez_compressed(out,vertices_cm=actual['vertices_cm'],faces=actual['faces'],material_indices=actual['material_indices'],corner_normals=actual['corner_normals'])
        rows.append({'prototype':row['prototype'],'lod':row['lod'],'fbx_sha256':row['fbx_sha256'],'array_sha256':row['array_sha256'],'serialized_arrays':out.relative_to(OUT).as_posix(),'serialized_arrays_sha256':sha(out),'axes':actual['axes'],**facts})
        if index==0:
            for label,change in (
                ('double_unit_scale',lambda x:x.update(unit_scale=100)),('wrong_name',lambda x:x.update(model='OTHER')),
                ('wrong_Y_axis',lambda x:x['axes'].update(CoordAxisSign=1)),('vertex_changed',lambda x:x['vertices_cm'].__setitem__((0,0),x['vertices_cm'][0,0]+1)),
                ('face_reversed',lambda x:x['faces'].__setitem__(0,x['faces'][0,::-1])),('material_swapped',lambda x:x['material_indices'].__setitem__(0,(int(x['material_indices'][0])+1)%len(x['material_slots']))),
                ('zero_normal',lambda x:x['corner_normals'].__setitem__(0,0)),('extra_uv',lambda x:x.update(uv_count=1))):
                corrupted=copy.deepcopy(actual);change(corrupted)
                try:validate(corrupted,row,expected)
                except AssertionError:negative.append(label)
                else:raise AssertionError('negative control survived: '+label)
    result={'schema':1,'status':'PASS_PERSISTED_LOD_EXPORTS_ONLY','acceptance_eligible':False,'saved_readback_sha256':sha(OUT/'saved-readback.json'),
        'verifier_sha256':sha(__file__),'binary_parser_sha256':sha(H.PARSER_DIR/'parse_fbx.py'),'files':len(rows),'rows':rows,'negative_controls_rejected':negative,
        'limits':['No Unreal import or runtime LOD selection/culling/stereo proof','Serialized normal arrays are actual exported values; do not substitute authored normals after cm conversion']}
    path=OUT/'export-verification.json';assert not path.exists();path.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'files':len(rows),'negative_controls':negative,'max_position_error_cm':max(r['max_position_error_cm'] for r in rows)}))
if __name__=='__main__':main()

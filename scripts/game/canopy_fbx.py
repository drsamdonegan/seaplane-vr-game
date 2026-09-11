"""Standalone binary FBX readback; no bpy, editor or scene mutation."""
from pathlib import Path
import importlib,json,sys,types
import numpy as np

def child(e,n):return next(v for v in e.elems if v.id==n.encode())
def name(e):return e.props[1].split(b'\0')[0].decode()
def properties(e):return {p.props[0].decode():list(p.props[4:]) for p in child(e,'Properties70').elems if p.id==b'P'}
def parse(path,allow_unmaterialed=False):
    env=json.loads(Path(__file__).with_name('env.json').read_text(encoding='utf-8-sig'))
    folders=list(Path(env['blender']).parent.glob('*/scripts/addons_core/io_scene_fbx'))
    assert len(folders)==1,'Configured Blender standalone parser is ambiguous/missing'
    package=types.ModuleType('_canopy_binary_fbx');package.__path__=[str(folders[0])];sys.modules[package.__name__]=package
    parser=importlib.import_module(package.__name__+'.parse_fbx');root,version=parser.parse(str(path))
    objects=child(root,'Objects').elems;models=[o for o in objects if o.id==b'Model'];geometries=[o for o in objects if o.id==b'Geometry']
    assert len(models)==len(geometries)==1;model,g=models[0],geometries[0]
    connections=[c.props for c in child(root,'Connections').elems if c.id==b'C' and c.props[0]==b'OO']
    assert [dst for _,src,dst in connections if src==g.props[0]]==[model.props[0]] and [dst for _,src,dst in connections if src==model.props[0]]==[0]
    props=properties(model)
    for key in ('Lcl Translation','Lcl Rotation','Lcl Scaling','GeometricTranslation','GeometricRotation','GeometricScaling','PreRotation','PostRotation','RotationOffset','RotationPivot','ScalingOffset','ScalingPivot'):
        default=[1,1,1] if key in ('Lcl Scaling','GeometricScaling') else [0,0,0]
        assert np.allclose(props.get(key,default),default,rtol=0,atol=1e-7),key
    v=np.array(child(g,'Vertices').props[0]).reshape(-1,3);raw=np.array(child(g,'PolygonVertexIndex').props[0]);assert len(raw)%3==0
    stream=raw.reshape(-1,3);assert (stream[:,:2]>=0).all() and (stream[:,2]<0).all();faces=np.where(stream<0,-stream-1,stream)
    byid={o.props[0]:name(o) for o in objects if o.id==b'Material'};materials=[byid[src] for _,src,dst in connections if src in byid and dst==model.props[0]]
    layer=next((e for e in g.elems if e.id==b'LayerElementMaterial'),None)
    if layer is None:
        assert allow_unmaterialed and not materials,'Render geometry requires its material layer'
        mi=np.zeros(len(faces),dtype=np.int32)
    else:
        assert child(layer,'MappingInformationType').props[0] in (b'ByPolygon',b'AllSame');mi=np.array(child(layer,'Materials').props[0])
    if len(mi)==1:mi=np.repeat(mi,len(faces))
    layer=child(g,'LayerElementNormal');normal=np.array(child(layer,'Normals').props[0]).reshape(-1,3)
    reference=child(layer,'ReferenceInformationType').props[0]
    if reference==b'IndexToDirect':normal=normal[np.array(child(layer,'NormalsIndex').props[0])]
    else:assert reference==b'Direct'
    mapping=child(layer,'MappingInformationType').props[0]
    if mapping in (b'ByVertice',b'ByVertex'):normal=normal[faces.reshape(-1)]
    else:assert mapping==b'ByPolygonVertex'
    gp=properties(child(root,'GlobalSettings'))
    return {'model':name(model),'geometry':name(g),'vertices_cm':v,'faces':faces,'material_slots':materials,'material_indices':mi,'corner_normals':normal,
      'uv_count':sum(o.id==b'LayerElementUV' for o in g.elems),'color_count':sum(o.id==b'LayerElementColor' for o in g.elems),
      'unit_scale':gp['UnitScaleFactor'][0],'axes':{k:gp[k][0] for k in ('UpAxis','UpAxisSign','FrontAxis','FrontAxisSign','CoordAxis','CoordAxisSign')},'version':version}

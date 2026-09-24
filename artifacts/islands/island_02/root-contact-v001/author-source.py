"""Save reversible root modifiers while retaining shared original plant meshes."""
from pathlib import Path
import bpy,numpy as np,json,runpy,os,hashlib,time
H=Path(__file__).parent;P=H.with_name('cliff-topology-v011');S=P/'DriftwoodCove_CliffTopology.blend';TARGET=H/'DriftwoodCove_RootContacts.blend'

def group():
    q=json.loads((H/'smooth-config.json').read_text());base=q['base_height_local_m'];span=q['preserve_above_local_m']-base
    g=bpy.data.node_groups.new('Island02_SmoothRootContact','GeometryNodeTree');g.is_modifier=True
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    shrink=g.interface.new_socket(name='Root Width',in_out='INPUT',socket_type='NodeSocketFloat');shrink.default_value=1;shrink.min_value=.3;shrink.max_value=1
    depth=g.interface.new_socket(name='Root Depth',in_out='INPUT',socket_type='NodeSocketFloat');depth.default_value=0;depth.min_value=0;depth.max_value=3
    n=g.nodes;L=g.links;inp=n.new('NodeGroupInput');out=n.new('NodeGroupOutput')
    def connect(value,socket):
        if isinstance(value,bpy.types.NodeSocket):L.new(value,socket)
        else:socket.default_value=value
    def math(op,*args):
        node=n.new('ShaderNodeMath');node.operation=op
        for i,v in enumerate(args):connect(v,node.inputs[i])
        return node.outputs[0]
    def sep(socket):
        x=n.new('ShaderNodeSeparateXYZ');L.new(socket,x.inputs[0]);return x.outputs
    def combine(x,y,z):
        node=n.new('ShaderNodeCombineXYZ')
        for v,s in zip([x,y,z],node.inputs):connect(v,s)
        return node.outputs[0]
    def store(geometry,name,value,domain):
        x=n.new('GeometryNodeStoreNamedAttribute');x.data_type='FLOAT_VECTOR';x.domain=domain;L.new(geometry,x.inputs['Geometry']);x.inputs['Name'].default_value=name;L.new(value,x.inputs['Value']);return x.outputs['Geometry']
    def attr(name):
        x=n.new('GeometryNodeInputNamedAttribute');x.data_type='FLOAT_VECTOR';x.inputs['Name'].default_value=name;return x.outputs['Attribute']
    geometry=store(inp.outputs['Geometry'],'_root_original_position',n.new('GeometryNodeInputPosition').outputs['Position'],'POINT')
    geometry=store(geometry,'_root_original_normal',n.new('GeometryNodeInputNormal').outputs['Normal'],'CORNER')
    x,y,z=sep(attr('_root_original_position'));nx,ny,nz=sep(attr('_root_original_normal'))
    t=math('MINIMUM',1,math('MAXIMUM',0,math('DIVIDE',math('SUBTRACT',z,base),span)))
    w=math('SUBTRACT',1,math('MULTIPLY',math('MULTIPLY',t,t),math('SUBTRACT',3,math('MULTIPLY',2,t))))
    scale=math('SUBTRACT',1,math('MULTIPLY',math('SUBTRACT',1,inp.outputs['Root Width']),w))
    target=combine(math('MULTIPLY',x,scale),math('MULTIPLY',y,scale),math('SUBTRACT',z,math('MULTIPLY',inp.outputs['Root Depth'],w)))
    position=n.new('GeometryNodeSetPosition');L.new(geometry,position.inputs['Geometry']);L.new(target,position.inputs['Position'])
    dw=math('MULTIPLY',-6/span,math('MULTIPLY',t,math('SUBTRACT',1,t)))
    ds=math('MULTIPLY',math('SUBTRACT',inp.outputs['Root Width'],1),dw)
    nnx=math('DIVIDE',nx,scale);nny=math('DIVIDE',ny,scale)
    nnz=math('DIVIDE',math('SUBTRACT',nz,math('MULTIPLY',ds,math('ADD',math('MULTIPLY',x,nnx),math('MULTIPLY',y,nny)))),math('SUBTRACT',1,math('MULTIPLY',inp.outputs['Root Depth'],dw)))
    normalize=n.new('ShaderNodeVectorMath');normalize.operation='NORMALIZE';L.new(combine(nnx,nny,nnz),normalize.inputs[0])
    normal=n.new('GeometryNodeSetMeshNormal');normal.mode='FREE';normal.domain='CORNER';L.new(position.outputs['Geometry'],normal.inputs['Mesh']);L.new(normalize.outputs['Vector'],normal.inputs['Custom Normal']);geometry=normal.outputs['Mesh']
    for name in ['_root_original_position','_root_original_normal']:
        remove=n.new('GeometryNodeRemoveAttribute');L.new(geometry,remove.inputs['Geometry']);remove.inputs['Name'].default_value=name;geometry=remove.outputs['Geometry']
    L.new(geometry,out.inputs['Geometry'])
    for i,node in enumerate(n):node.location=(i%10*210,-(i//10)*190)
    return g,shrink.identifier,depth.identifier

def run():
    assert Path(bpy.data.filepath).resolve()==S.resolve() and not TARGET.exists()
    start=time.monotonic();proposal=json.loads((H/'proposal.json').read_text());proof=json.loads((H/'contact-verification.json').read_text());assert not proof['parity_failures'] and not proposal['unresolved']
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];sig=G['signature'];snapshot=runpy.run_path(str(H.with_name('cliff-cage-v067')/'save-study.py'))['plant_snapshot'];parent=json.loads((P/'source-readback.json').read_text());assert snapshot(sig)==parent['plant_signatures'] and json.loads(json.dumps(sig(bpy.data.objects['SM_Island02_Continuous69'])))==parent['terrain_signature']
    g,sid,did=group();modifiers=[]
    for row in proposal['rows']:
        if not row['trials']:continue
        o=bpy.data.objects[row['name']];assert not o.modifiers;mod=o.modifiers.new('Root contact — enable viewport on isolated plant','NODES');mod.show_viewport=False;mod.show_render=True;mod.node_group=g;getattr(mod.properties.inputs,sid).value=row['shrink'];getattr(mod.properties.inputs,did).value=row['depth_local_m'];o['island02_root_contact']=json.dumps({k:row[k] for k in ['shrink','depth_local_m','depth_world_m']},sort_keys=True);modifiers.append(o.name)
    # Avoid evaluating hundreds of otherwise shared high-detail meshes simultaneously
    # in the authoring viewport. Render evaluation remains enabled; runtime uses HISM.
    F=runpy.run_path(str(H/'smooth-fit.py'));checks=[]
    for i in [0,131,194,329,565]:
        row=proposal['rows'][i];o=bpy.data.objects[row['name']];m=o.data;v=arr(m.vertices,'co',3,np.float32);normal=arr(m.corner_normals,'vector',3,np.float32);loops=arr(m.loops,'vertex_index',1,np.int32);expected=F['deform'](v,row['shrink'],row['depth_local_m']);expected_normals=F['normals'](v,loops,normal,row['shrink'],row['depth_local_m']);mod=o.modifiers[0];mod.show_viewport=True;bpy.context.view_layer.update();evaluated=o.evaluated_get(bpy.context.evaluated_depsgraph_get());actual=evaluated.to_mesh()
        try:
            a=arr(actual.vertices,'co',3,np.float32);n=arr(actual.corner_normals,'vector',3,np.float32);pos=float(np.max(np.abs(a-expected)));angle=float(np.max(np.linalg.norm(n-expected_normals,axis=1)));assert pos<2e-5 and angle<2e-4,(i,pos,angle);checks.append(dict(id=i,maximum_position_error_m=pos,maximum_corner_normal_vector_error=angle,upper_positions_exact=bool(np.array_equal(a[v[:,2]>=.65],v[v[:,2]>=.65]))))
        finally:evaluated.to_mesh_clear();mod.show_viewport=False;bpy.context.view_layer.update()
    assert snapshot(sig)==parent['plant_signatures']
    scene=bpy.context.scene;scene['island02_root_contact_source']='root-contact-v001';scene['island02_root_viewport_policy']='Shared base meshes preserved. Enable Root contact modifier on an isolated plant to inspect it; render modifiers are enabled. Unreal implementation must preserve HISM/LOD sharing.'
    bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True,check_existing=False)
    with TARGET.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(TARGET),use_scripts=False,load_ui=False);assert len(bpy.data.objects)==823 and snapshot(sig)==parent['plant_signatures']
    assert len([o for o in bpy.data.objects if o.name in modifiers and len(o.modifiers)==1 and o.modifiers[0].show_render and not o.modifiers[0].show_viewport])==231
    report=dict(result='PROCEDURAL_ROOT_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(TARGET),sha256=digest,source_bytes=TARGET.stat().st_size,modified_plants=231,unchanged_plants=591,all_base_meshes_and_poses_exact=True,accepted_terrain_exact=True,source_modifier_checks=checks,viewport_modifiers_default_off=True,render_modifiers_on=True,native_integrated=False,elapsed=time.monotonic()-start)
    (H/'source-manifest.json').write_text(json.dumps(report,indent=2)+'\n');return report

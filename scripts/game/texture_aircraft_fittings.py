"""Blender MCP: UV and bake the complete fittings surface set."""
from pathlib import Path
import hashlib,json,math,os,time
import bpy
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
ROLES=['Float','Metal','Steel','Wood','Glass']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def graph(mat,role,p):
    n=mat.node_tree.nodes;l=mat.node_tree.links;n.clear()
    def node(kind,name):q=n.new(kind);q.name=name;return q
    def bind(v,s):
        if isinstance(v,(int,float,tuple,list)):s.default_value=v
        else:l.new(v,s)
    def op(operation,*values):
        q=node('ShaderNodeMath',operation);q.operation=operation
        for i,v in enumerate(values):bind(v,q.inputs[i])
        return q.outputs[0]
    geo=node('ShaderNodeNewGeometry','Source centimetres');split=node('ShaderNodeSeparateXYZ','Axes');l.new(geo.outputs['Position'],split.inputs[0]);x,y,z=split.outputs
    scale=node('ShaderNodeVectorMath','Grain direction');scale.operation='MULTIPLY';l.new(geo.outputs['Position'],scale.inputs[0]);scale.inputs[1].default_value=(.7,.012,.22) if role=='Wood' else (1.5,1.5,.07)
    noise=node('ShaderNodeTexNoise','Fine grain');l.new(scale.outputs[0],noise.inputs['Vector']);noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=3
    broad=node('ShaderNodeTexNoise','Broad variation');l.new(geo.outputs['Position'],broad.inputs['Vector']);broad.inputs['Scale'].default_value=.03;broad.inputs['Detail'].default_value=2
    values=p['materials'][role];factor=op('ADD',.85,op('MULTIPLY',noise.outputs['Fac'],.3));height=op('MULTIPLY',noise.outputs['Fac'],.0005)
    if role=='Wood':
        band=op('SINE',op('MULTIPLY',z,math.pi/1.8));factor=op('MULTIPLY',op('ADD',.86,op('MULTIPLY',band,.14)),op('ADD',.66,op('MULTIPLY',noise.outputs['Fac'],.68)))
    if role=='Float':
        circum=op('MULTIPLY',op('ARCTAN2',op('DIVIDE',op('ADD',z,35),20),op('DIVIDE',op('SUBTRACT',op('ABSOLUTE',y),440),22.5)),22.5)
        da=op('PINGPONG',op('ADD',x,10),20);db=op('PINGPONG',circum,math.pi*22.5/3)
        seam=op('MAXIMUM',0,op('SUBTRACT',1,op('DIVIDE',op('MINIMUM',da,db),.15)))
        factor=op('MULTIPLY',op('ADD',.92,op('MULTIPLY',broad.outputs['Fac'],.16)),op('SUBTRACT',1,op('MULTIPLY',seam,.32)));height=op('MULTIPLY',seam,-.02)
    color=node('ShaderNodeVectorMath','Base colour');color.operation='SCALE';color.inputs[0].default_value=values['base'];l.new(factor,color.inputs['Scale'])
    rough=op('ADD',values['roughness'],op('MULTIPLY',op('SUBTRACT',noise.outputs['Fac'],.5),.08))
    bump=node('ShaderNodeBump','Surface relief');bump.inputs['Distance'].default_value=1;bump.inputs['Strength'].default_value=1;l.new(height,bump.inputs['Height'])
    bsdf=node('ShaderNodeBsdfPrincipled','Finish');l.new(color.outputs[0],bsdf.inputs['Base Color']);l.new(rough,bsdf.inputs['Roughness']);bsdf.inputs['Metallic'].default_value=values['metallic'];l.new(bump.outputs['Normal'],bsdf.inputs['Normal'])
    if role=='Glass':bsdf.inputs['Alpha'].default_value=values['alpha']
    output=node('ShaderNodeOutputMaterial','Output');l.new(bsdf.outputs[0],output.inputs['Surface']);packed=node('ShaderNodeCombineXYZ','ORM');packed.inputs['X'].default_value=1;l.new(rough,packed.inputs['Y']);packed.inputs['Z'].default_value=values['metallic']
    emit=node('ShaderNodeEmission','BakeEmission');target=node('ShaderNodeTexImage','BakeTarget');n.active=target
    return dict(mat=mat,output=output,bsdf=bsdf,emit=emit,target=target,Base=color.outputs[0],ORM=packed.outputs[0])
def main():
    profile=ROOT/'scripts/game/aircraft_fittings.json';p=json.loads(profile.read_text());out=ROOT/p['source_directory'];manifest=json.loads((out/'geometry-manifest.json').read_text())
    assert p['stage']=='GEOMETRY_SAVED' and Path(bpy.data.filepath).resolve()==(out/'S21_Fittings.blend').resolve() and not bpy.data.is_dirty and all(sha(out/k)==v for k,v in manifest['files'].items())
    backup=ROOT/'gates/aircraft-fittings/source-1/S21_FittingsGeometry.blend';assert not backup.exists();backup.write_bytes((out/'S21_Fittings.blend').read_bytes());v=[];faces=[];normal=[];roles=[];ranges={};count=0
    for row in manifest['parts']:
        obj=bpy.data.objects[row['name']];a=np.load(out/(row['name']+'-geometry.npz'));offset=len(v);v.extend([tuple(obj.matrix_world@vert.co) for vert in obj.data.vertices]);faces.extend((a['faces']+offset).tolist());normal.extend(a['normals'].tolist());roles.extend(a['roles'].tolist());ranges[row['part']]=[count,count+len(a['faces'])];count+=len(a['faces'])
    mesh=bpy.data.meshes.new('FittingsBakeProxy');mesh.from_pydata(v,[],faces)
    for role in ROLES:mesh.materials.append(bpy.data.materials['Fitting_'+role])
    for f,role in zip(mesh.polygons,roles):f.material_index=role;f.use_smooth=True
    mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',np.array(normal,dtype=np.float32).ravel());mesh.update();proxy=bpy.data.objects.new('FittingsBakeProxy',mesh);bpy.context.scene.collection.objects.link(proxy)
    bpy.ops.object.select_all(action='DESELECT');proxy.select_set(True);bpy.context.view_layer.objects.active=proxy;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(p['uv_angle_degrees']),island_margin=p['uv_margin'],correct_aspect=True,scale_to_bounds=True);bpy.ops.object.mode_set(mode='OBJECT')
    uv=np.array([tuple(v.uv) for v in mesh.uv_layers[0].data],dtype=np.float32).reshape(-1,3,2);area=np.abs(np.cross(uv[:,1].astype(float)-uv[:,0],uv[:,2].astype(float)-uv[:,0]))/2;bad=np.flatnonzero(area<=1e-12)
    assert len(bad)<64 and np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
    repair=[]
    if len(bad):
        xyz=np.array(v)[np.array(faces)[bad]];geo=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)/2;assert geo.max()<.001,'Inspect collapsed UVs on substantial faces'
        uv[:,:,1]*=(p['atlas_size']-64)/p['atlas_size']
        for j,i in enumerate(bad):uv[i]=np.array([[16+j*64,p['atlas_size']-48],[48+j*64,p['atlas_size']-48],[16+j*64,p['atlas_size']-16]],dtype=float)/p['atlas_size'];repair.append(dict(triangle=int(i),area_cm2=float(geo[j])))
        mesh.uv_layers[0].data.foreach_set('uv',uv.ravel());mesh.update()
    area=np.abs(np.cross(uv[:,1].astype(float)-uv[:,0],uv[:,2].astype(float)-uv[:,0]))/2;assert area.min()>1e-12
    for row in manifest['parts']:
        obj=bpy.data.objects[row['name']];first,last=ranges[row['part']];obj.data.uv_layers.new(name='UVMap').data.foreach_set('uv',uv[first:last].ravel());obj.data.update();a=dict(np.load(out/(row['name']+'-geometry.npz')));a['uv']=uv[first:last].reshape(-1,2);np.savez_compressed(out/(row['name']+'.npz'),**a)
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=4;scene.render.threads_mode='FIXED';scene.render.threads=12;scene.render.bake.margin=p['bake_margin_pixels'];scene.render.bake.use_clear=True;scene.render.bake.use_selected_to_active=False;scene.render.bake.normal_space='TANGENT';scene.render.bake.normal_r='POS_X';scene.render.bake.normal_g='POS_Y';scene.render.bake.normal_b='POS_Z'
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.exposure=0;scene.view_settings.gamma=1
    hidden={o.name:o.hide_render for o in scene.objects if o!=proxy}
    for o in scene.objects:o.hide_render=o!=proxy;o.select_set(o==proxy)
    graphs=[graph(bpy.data.materials['Fitting_'+role],role,p) for role in ROLES];reports=[]
    for kind in ['Base','ORM','Normal']:
        image=bpy.data.images.new('T_S21_Fittings_'+kind,width=p['atlas_size'],height=p['atlas_size'],alpha=False,float_buffer=False);image.colorspace_settings.name='sRGB' if kind=='Base' else 'Non-Color'
        for g in graphs:
            g['target'].image=image;g['mat'].node_tree.nodes.active=g['target'];l=g['mat'].node_tree.links
            if kind=='Normal':l.new(g['bsdf'].outputs[0],g['output'].inputs['Surface'])
            else:l.new(g[kind],g['emit'].inputs['Color']);l.new(g['emit'].outputs[0],g['output'].inputs['Surface'])
        start=time.monotonic();bpy.ops.object.bake(type='NORMAL' if kind=='Normal' else 'EMIT');file=out/('T_S21_Fittings_'+kind+'.png');assert not file.exists();image.filepath_raw=str(file);image.file_format='PNG';image.save();reports.append(dict(kind=kind,sha256=sha(file),seconds=time.monotonic()-start));write(out/'bake-progress.json',reports)
    for g in graphs:g['mat'].node_tree.links.new(g['bsdf'].outputs[0],g['output'].inputs['Surface'])
    for name,value in hidden.items():bpy.data.objects[name].hide_render=value
    proxy.hide_render=True;bpy.ops.wm.save_as_mainfile(filepath=str(out/'S21_Fittings.blend'));bpy.ops.wm.open_mainfile(filepath=str(out/'S21_Fittings.blend'),use_scripts=False,load_ui=False)
    for row in manifest['parts']:
        a=np.load(out/(row['name']+'.npz'));obj=bpy.data.objects[row['name']];assert np.array_equal(np.array([tuple(v.uv) for v in obj.data.uv_layers[0].data],dtype=np.float32),a['uv'])
        assert np.array_equal(np.array([tuple(v.co) for v in obj.data.vertices],dtype=np.float32),a['xyz']) and np.abs(np.array([tuple(n.vector) for n in obj.data.corner_normals])-a['normals']).max()<1e-6
    assert not bpy.data.is_dirty and sha(ROOT/p['source_blend'])==p['source_sha256'];manifest.update(result='FITTINGS_TEXTURES_BAKED',uv_repair=repair,total_uv_area=float(area.sum()),minimum_uv_area=float(area.min()),textures=reports,source_reopened_clean=True,pid=os.getpid(),files={f.name:sha(f) for f in out.iterdir() if f.is_file() and f.name!='manifest.json'})
    write(out/'manifest.json',manifest);p['stage']='BAKED';write(profile,p);return dict(result=manifest['result'],triangles=count,uv_repaired_triangles=len(repair),source_reopened_clean=True)

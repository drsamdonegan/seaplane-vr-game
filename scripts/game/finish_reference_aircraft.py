"""Blender MCP: physical-location wear, shared PBR atlas, identity FBX exports."""
from pathlib import Path
import importlib.util, json, math, hashlib
import bpy, bmesh
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
P=json.loads((ROOT/'scripts/game/reference_aircraft.json').read_text()); OUT=ROOT/P['output']
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def graph(material,part,role):
    material.use_nodes=True; n=material.node_tree.nodes; l=material.node_tree.links; n.clear()
    def node(kind,name=''): q=n.new(kind); q.name=name or kind; return q
    def bind(value,socket):
        if isinstance(value,(int,float,tuple,list)):socket.default_value=value
        else:l.new(value,socket)
    def calc(op,*v):
        q=node('ShaderNodeMath',op);q.operation=op
        for i,a in enumerate(v):bind(a,q.inputs[i])
        return q.outputs[0]
    def mix(a,b,t):
        q=node('ShaderNodeMixRGB','Layer');q.blend_type='MIX';bind(t,q.inputs[0]);bind(a,q.inputs[1]);bind(b,q.inputs[2]);return q.outputs[0]
    def ramp(a,b,x):return calc('MINIMUM',1,calc('MAXIMUM',0,calc('DIVIDE',calc('SUBTRACT',x,a),b-a)))
    def band(x,low,high,feather=1):return calc('MULTIPLY',ramp(low-feather,low,x),calc('SUBTRACT',1,ramp(high,high+feather,x)))
    def noise(pos,scale,detail=2):
        q=node('ShaderNodeTexNoise','Wear variation');bind(pos,q.inputs['Vector']);q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=detail;return q.outputs['Fac']
    def distance(x,period,offset=0):return calc('PINGPONG',calc('ADD',x,offset),period/2)
    geo=node('ShaderNodeNewGeometry'); sep=node('ShaderNodeSeparateXYZ');l.new(geo.outputs['Position'],sep.inputs[0]);x,y,z=sep.outputs
    normal=node('ShaderNodeSeparateXYZ');l.new(geo.outputs['Normal'],normal.inputs[0]);up=ramp(.1,.95,normal.outputs['Z'])
    broad=noise(geo.outputs['Position'],.015);fine=noise(geo.outputs['Position'],.85);grain=noise(geo.outputs['Position'],4.5,1)
    base={'Red':P['paint_linear'],'Cream':P['cream_linear'],'Metal':[.23,.25,.24],'Rubber':[.012,.013,.012],'Wood':[.25,.1,.027],'Leather':[.055,.021,.009],'Green':[.08,.14,.023],'Black':[.024,.021,.018],'Repair':[.31,.025,.014]}[role]
    color=(*base,1);rough=.5;metal=.08;height=0
    painted=role in ['Red','Cream','Green','Repair']
    if painted:
        color=mix((*base,1),tuple(min(1,v*1.5+.015) for v in base)+(1,),calc('MULTIPLY',up,calc('MULTIPLY',broad,.8)))
        if part in ['Fin','Rudder']:
            color=mix(color,(.075,.12,.027,1),band(x,-343,-310,.15)); color=mix(color,(.61,.48,.29,1),band(x,-376,-344,.15))
        a=x; b=z; pa=65;pb=44
        if part in ['Hull','Nacelle']:
            b=calc('MULTIPLY',calc('ARCTAN2',calc('SUBTRACT',z,22),y),56);pa=72;pb=58
        elif part in ['Wing','AileronL','AileronR','Stabiliser','Elevator']:a=y;b=x;pa=68;pb=72
        elif part in ['Fin','Rudder']:a=z;b=x;pa=44;pb=55
        da=distance(a,pa,13);db=distance(b,pb,9); seam=calc('SUBTRACT',1,ramp(.13,.42,calc('MINIMUM',da,db)))
        d1=calc('SQRT',calc('ADD',calc('POWER',distance(a,pa,11.5),2),calc('POWER',distance(b,6.5),2)))
        d2=calc('SQRT',calc('ADD',calc('POWER',distance(b,pb,7.5),2),calc('POWER',distance(a,6.5),2)))
        rivet=calc('SUBTRACT',1,ramp(.24,.6,calc('MINIMUM',d1,d2)))
        # Panel seams stay dark. Most exposed-metal wear belongs to actual access
        # and leading edges, not a uniform bright grid over every panel.
        edge=calc('MULTIPLY',.12,calc('MULTIPLY',ramp(.5,.75,broad),calc('SUBTRACT',1,ramp(.5,2.7,calc('MINIMUM',da,db)))))
        if part=='Hull':
            repair=calc('MULTIPLY',band(x,-97,-42),calc('MULTIPLY',band(z,12,49),ramp(35,52,y)))
            color=mix(color,(.28,.019,.012,1),repair)
            contact=calc('MULTIPLY',band(x,52,168,12),calc('MULTIPLY',ramp(43,58,calc('ABSOLUTE',y)),band(z,33,68,5)))
            edge=calc('MAXIMUM',edge,contact)
            soot=calc('MULTIPLY',band(x,130,303,22),calc('MULTIPLY',band(z,35,58,9),ramp(47,57,calc('ABSOLUTE',y))))
            color=mix(color,(.025,.015,.009,1),calc('MULTIPLY',soot,calc('ADD',.25,calc('MULTIPLY',broad,.65))))
        if part in ['Wing','AileronL','AileronR']:
            leading=calc('SUBTRACT',124,calc('MULTIPLY',calc('POWER',y,2),.00026));scrub=calc('SUBTRACT',1,ramp(0,3,calc('ABSOLUTE',calc('SUBTRACT',x,leading))))
            edge=calc('MAXIMUM',edge,scrub)
            if part=='Wing':
                walk=calc('MULTIPLY',band(calc('ABSOLUTE',y),63,103,.8),calc('MULTIPLY',band(x,25,100,.8),up));color=mix(color,(.022,.019,.016,1),calc('MULTIPLY',walk,calc('SUBTRACT',1,calc('MULTIPLY',ramp(.52,.8,fine),.55))))
                patch=calc('MULTIPLY',band(calc('ABSOLUTE',y),211,249,.25),calc('MULTIPLY',band(x,3,38,.25),up));color=mix(color,(.285,.026,.017,1),patch)
        # Broad grime and clustered exposed primer survive a normal VR viewing distance.
        grime=calc('MULTIPLY',ramp(.53,.76,broad),.32)
        color=mix(color,(.075,.037,.022,1),grime)
        chip=calc('MULTIPLY',edge,ramp(.48,.65,fine));chips=calc('MULTIPLY',chip,ramp(.32,.61,grain))
        color=mix(color,(.16,.155,.125,1),chip);color=mix(color,(.38,.39,.35,1),calc('MULTIPLY',chips,.8))
        color=mix(color,(.026,.015,.008,1),calc('MULTIPLY',seam,.86));color=mix(color,(.13,.12,.09,1),calc('MULTIPLY',rivet,.65))
        rough=calc('ADD',P['paint_roughness'],calc('ADD',calc('MULTIPLY',broad,.19),calc('MULTIPLY',chip,.12)));metal=calc('ADD',.12,calc('MULTIPLY',chips,.46));height=calc('ADD',calc('MULTIPLY',seam,-.009),calc('MULTIPLY',rivet,.014))
        if part in ['FloatL','FloatR']:
            water=calc('ADD',P['float_waterline_cm'],calc('MULTIPLY',calc('SUBTRACT',broad,.5),5));depth=calc('SUBTRACT',water,z);stain=ramp(-1,9,depth)
            color=mix(color,(.071,.061,.025,1),calc('MULTIPLY',stain,.64));salt=calc('MULTIPLY',band(depth,-3,1,1),ramp(.43,.7,fine));color=mix(color,(.4,.36,.24,1),calc('MULTIPLY',salt,.6));rough=calc('ADD',rough,calc('MULTIPLY',stain,.14))
    elif role=='Wood':
        wave=calc('SINE',calc('ADD',calc('MULTIPLY',y,1.3),calc('MULTIPLY',broad,13)));color=mix((.16,.055,.014,1),(.35,.16,.046,1),calc('ADD',.5,calc('MULTIPLY',wave,.23)));rough=calc('ADD',.36,calc('MULTIPLY',fine,.18));height=calc('MULTIPLY',grain,.005)
    elif role=='Metal':color=mix((.24,.25,.23,1),(.1,.065,.032,1),calc('MULTIPLY',ramp(.52,.78,fine),.45));rough=calc('ADD',.32,calc('MULTIPLY',broad,.25));metal=.85
    elif role=='Leather':color=mix((.045,.018,.008,1),(.13,.059,.02,1),calc('MULTIPLY',fine,.6));rough=.69;height=calc('MULTIPLY',grain,.018)
    else:rough=.64;height=calc('MULTIPLY',grain,.004)
    bs=node('ShaderNodeBsdfPrincipled','Finish');bind(color,bs.inputs['Base Color']);bind(rough,bs.inputs['Roughness']);bind(metal,bs.inputs['Metallic'])
    bump=node('ShaderNodeBump','Wear relief');bind(height,bump.inputs['Height']);bump.inputs['Distance'].default_value=1;l.new(bump.outputs[0],bs.inputs['Normal'])
    output=node('ShaderNodeOutputMaterial');l.new(bs.outputs[0],output.inputs[0]);orm=node('ShaderNodeCombineXYZ');orm.inputs[0].default_value=1;bind(rough,orm.inputs[1]);bind(metal,orm.inputs[2]);em=node('ShaderNodeEmission');target=node('ShaderNodeTexImage','BakeTarget');n.active=target
    return dict(mat=material,Base=color,ORM=orm.outputs[0],bs=bs,out=output,emit=em,target=target)

def prepare():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==(OUT/'ReferenceFloatplane.blend').resolve()
    parts=[o for o in bpy.context.scene.objects if 'reference_part' in o and o['reference_part']!='WindscreenGlass']
    graphs=[];allroles={}
    for obj in [o for o in bpy.context.scene.objects if 'reference_part' in o]:
        bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001);bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.000001);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(obj.data);bm.free();obj.data.update()
        if obj['reference_part'] in ['Wing','AileronL','AileronR','Stabiliser','Elevator']:
            # Flat internal/end caps must not pull the smooth airfoil normals sideways.
            for f in obj.data.polygons:
                if abs(f.normal.y)>.85:f.use_smooth=False
        if obj not in parts:continue
        part=obj['reference_part']; used=sorted(set(f.material_index for f in obj.data.polygons)); mapping={}
        original=list(obj.data.materials)
        for index in used:
            role=original[index].name;mat=bpy.data.materials.new(part+'_'+role);graphs.append(graph(mat,part,role));mapping[index]=mat
        for index,mat in mapping.items():obj.data.materials[index]=mat
        allroles[part]=[mat.name for mat in obj.data.materials]
    # One multi-object unwrap packs every part into the same atlas without changing pivots.
    bpy.ops.object.select_all(action='DESELECT')
    for obj in parts:obj.select_set(True)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.004,area_weight=.25,correct_aspect=True);bpy.ops.object.mode_set(mode='OBJECT')
    # Bake proxy retains the unlit material roles and body-space locations.
    copies=[]
    for obj in parts:
        copy=obj.copy();copy.data=obj.data.copy();bpy.context.scene.collection.objects.link(copy);copies.append(copy)
    bpy.ops.object.select_all(action='DESELECT')
    for obj in copies:obj.select_set(True)
    bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();proxy=bpy.context.view_layer.objects.active;proxy.name='ReferenceBakeProxy';del proxy['reference_part'];proxy['bake_only']=True
    proxy.hide_render=True;proxy.hide_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'ReferenceFloatplane-uv.blend'));write(OUT/'uv.json',dict(parts=[o.name for o in parts],materials=[g['mat'].name for g in graphs],roles=allroles));return dict(result='UV_PREPARED',parts=len(parts),materials=len(graphs))

def bake():
    sc=bpy.context.scene;proxy=bpy.data.objects['ReferenceBakeProxy'];assert not bpy.data.is_dirty
    manifest=json.loads((OUT/'uv.json').read_text());graphs=[]
    for name in manifest['materials']:
        mat=bpy.data.materials[name];bs=mat.node_tree.nodes['Finish'];out=next(n for n in mat.node_tree.nodes if n.type=='OUTPUT_MATERIAL');orm=next(n for n in mat.node_tree.nodes if n.type=='COMBXYZ');em=next(n for n in mat.node_tree.nodes if n.type=='EMISSION');target=mat.node_tree.nodes['BakeTarget']
        base=bs.inputs['Base Color'].links[0].from_socket if bs.inputs['Base Color'].is_linked else tuple(bs.inputs['Base Color'].default_value)
        graphs.append(dict(mat=mat,bs=bs,out=out,ORM=orm.outputs[0],Base=base,emit=em,target=target))
    hidden={o.name:o.hide_render for o in sc.objects};bpy.ops.object.select_all(action='DESELECT')
    for o in sc.objects:o.hide_render=o!=proxy
    proxy.hide_set(False);proxy.select_set(True);bpy.context.view_layer.objects.active=proxy;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=P['bake_samples'];sc.render.threads_mode='FIXED';sc.render.threads=12;sc.render.bake.margin=P['bake_margin'];sc.render.bake.use_clear=True;sc.render.bake.use_selected_to_active=False
    sc.view_settings.view_transform='Standard';sc.view_settings.look='None';reports=[]
    for kind in ['Base','ORM','Normal']:
        img=bpy.data.images.new('T_Reference_'+kind,width=P['atlas_size'],height=P['atlas_size'],alpha=False);img.colorspace_settings.name='sRGB' if kind=='Base' else 'Non-Color'
        for g in graphs:
            l=g['mat'].node_tree.links;g['target'].image=img;g['mat'].node_tree.nodes.active=g['target']
            if kind=='Normal':l.new(g['bs'].outputs[0],g['out'].inputs[0])
            else:
                value=g[kind]
                if isinstance(value,tuple):g['emit'].inputs['Color'].default_value=value
                else:l.new(value,g['emit'].inputs['Color'])
                l.new(g['emit'].outputs[0],g['out'].inputs[0])
        bpy.ops.object.bake(type='NORMAL' if kind=='Normal' else 'EMIT');img.filepath_raw=str(OUT/('T_Reference_'+kind+'.png'));img.file_format='PNG';img.save();reports.append(dict(kind=kind,sha256=sha(Path(img.filepath_raw))));write(OUT/'bake-progress.json',reports)
    for g in graphs:g['mat'].node_tree.links.new(g['bs'].outputs[0],g['out'].inputs[0])
    for name,hide in hidden.items():bpy.data.objects[name].hide_render=hide
    proxy.hide_set(True);sc.view_settings.view_transform='AgX'
    # Replace all source roles with the exact three-texture shader used in Unreal.
    mat=bpy.data.materials.new('ReferenceSurface');mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links;bs=n.get('Principled BSDF')
    for kind in ['Base','ORM','Normal']:
        tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images['T_Reference_'+kind]
        if kind=='Base':l.new(tex.outputs['Color'],bs.inputs['Base Color'])
        elif kind=='Normal':normal=n.new('ShaderNodeNormalMap');l.new(tex.outputs['Color'],normal.inputs['Color']);l.new(normal.outputs[0],bs.inputs['Normal'])
        else:
            sep=n.new('ShaderNodeSeparateColor');l.new(tex.outputs['Color'],sep.inputs[0]);l.new(sep.outputs[1],bs.inputs['Roughness']);l.new(sep.outputs[2],bs.inputs['Metallic'])
    for name in manifest['parts']:
        obj=bpy.data.objects[name];obj.data.materials.clear();obj.data.materials.append(mat)
        for face in obj.data.polygons:face.material_index=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'ReferenceFloatplane-finished.blend'));return dict(result='PBR_BAKED',textures=reports)

def export():
    source=OUT/'ReferenceFloatplane-finished.blend';assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve();parts=[]
    for obj in list(bpy.context.scene.objects):
        if 'reference_part' not in obj:continue
        part=obj['reference_part'];mesh=obj.data;mesh.calc_loop_triangles();verts=np.array([list(v.co) for v in mesh.vertices],dtype=np.float32);faces=np.array([list(t.vertices) for t in mesh.loop_triangles],dtype=np.int32);loops=np.array([list(t.loops) for t in mesh.loop_triangles],dtype=np.int32);normal=np.array([list(n.vector) for n in mesh.corner_normals],dtype=np.float32)[loops].reshape(-1,3)
        uv=np.array([list(v.uv) for v in mesh.uv_layers[0].data],dtype=np.float32)[loops].reshape(-1,2) if mesh.uv_layers else np.zeros((len(faces)*3,2),dtype=np.float32)
        name='SM_Reference_'+part;obj.name='Author_'+name;exportmesh=bpy.data.meshes.new(name);exportmesh.from_pydata(verts.tolist(),[],faces.tolist());exportmesh.materials.append(bpy.data.materials['Glass' if part=='WindscreenGlass' else 'ReferenceSurface']);exportmesh.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.ravel());exportmesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',normal.ravel())
        for f in exportmesh.polygons:f.use_smooth=True
        temp=bpy.data.objects.new(name,exportmesh);bpy.context.scene.collection.objects.link(temp);bpy.ops.object.select_all(action='DESELECT');temp.select_set(True);bpy.context.view_layer.objects.active=temp
        bpy.ops.export_scene.fbx(filepath=str(OUT/(name+'.fbx')),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        np.savez_compressed(OUT/(name+'.npz'),xyz=verts,faces=faces,normals=normal,uv=uv);ue=verts*np.array([1,-1,1]);parts.append(dict(part=part,name=name,pivot_unreal_cm=list(obj['pivot_unreal_cm']),triangles=len(faces),bounds_unreal_cm=[ue.min(0).tolist(),ue.max(0).tolist()],material='Glass' if part=='WindscreenGlass' else 'Surface'))
        bpy.data.objects.remove(temp,do_unlink=True);bpy.data.meshes.remove(exportmesh);obj.name=name
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);write(OUT/'manifest.json',dict(parts=parts,triangles=sum(r['triangles'] for r in parts),files={f.name:sha(f) for f in OUT.iterdir() if f.suffix in ['.fbx','.png','.npz','.json'] and f.name!='manifest.json'},source_sha256=sha(source),body_datum='cm X forward, Y left, Z up; no 15 cm correction',stage='EXPORTED'));return dict(result='EXPORTED',parts=len(parts))

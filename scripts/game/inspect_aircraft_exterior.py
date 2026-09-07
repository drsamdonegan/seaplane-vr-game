"""Read-only Blender MCP survey of the accepted aircraft source."""
from pathlib import Path
import hashlib,json,os
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/aircraft/s21-runtime-boarding-source-v1/S21_RuntimeBoarding.blend'
SHA='a520d159234a16e2ba83bd37415b73d46cf905f7403136ddd9f5f90aae92ede9'
def main():
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==SHA
    assert not bpy.data.is_dirty and not bpy.data.filepath
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
    objects=[]
    for o in bpy.data.objects:
        row=dict(name=o.name,type=o.type,parent=o.parent.name if o.parent else None,hide_render=o.hide_render,
            matrix_world=[list(v) for v in o.matrix_world],modifiers=[dict(name=m.name,type=m.type) for m in o.modifiers])
        if o.type=='MESH':
            m=o.data;m.calc_loop_triangles();xyz=np.array([list(v.co) for v in m.vertices]);uv=[]
            for layer in m.uv_layers:
                a=np.array([list(v.uv) for v in layer.data]);uv.append(dict(name=layer.name,corners=len(a),min=a.min(0).tolist(),max=a.max(0).tolist(),unique=len(np.unique(a,axis=0))))
            row.update(mesh=m.name,vertices=len(m.vertices),polygons=len(m.polygons),triangles=len(m.loop_triangles),smooth_polygons=sum(f.use_smooth for f in m.polygons),
                bounds_local=[xyz.min(0).tolist(),xyz.max(0).tolist()],uv=uv,materials=[mat.name for mat in m.materials],
                materials_polygons={mat.name:sum(f.material_index==i for f in m.polygons) for i,mat in enumerate(m.materials)})
        objects.append(row)
    materials=[]
    for mat in bpy.data.materials:
        row=dict(name=mat.name,use_nodes=mat.use_nodes,diffuse_color=list(mat.diffuse_color),roughness=mat.roughness,metallic=mat.metallic,nodes=[])
        if mat.use_nodes:
            for n in mat.node_tree.nodes:
                values={}
                for v in n.inputs:
                    if hasattr(v,'default_value'):
                        x=v.default_value
                        if isinstance(x,(str,float,int,bool)):values[v.name]=x
                        elif hasattr(x,'__len__'):values[v.name]=list(x)
                row['nodes'].append(dict(name=n.name,type=n.type,inputs=values,image=n.image.filepath if n.type=='TEX_IMAGE' and n.image else None))
            row['links']=[dict(from_node=l.from_node.name,from_socket=l.from_socket.name,to_node=l.to_node.name,to_socket=l.to_socket.name) for l in mat.node_tree.links]
        materials.append(row)
    report=dict(result='AIRCRAFT_SOURCE_INSPECTED',pid=os.getpid(),source=str(SOURCE),source_sha256=SHA,dirty=bpy.data.is_dirty,
        unit_scale=bpy.context.scene.unit_settings.scale_length,objects=objects,materials=materials)
    assert not bpy.data.is_dirty and hashlib.sha256(SOURCE.read_bytes()).hexdigest()==SHA
    out=ROOT/'gates/aircraft-exterior/source-1/inspection.json';assert not out.exists();out.write_text(json.dumps(report,indent=2))
    return dict(result=report['result'],objects=len(objects),materials=len(materials),source_unchanged=True,receipt=str(out))

"""Read source corners, render buffers and source/render vertex colours."""
import unreal as U

def main(p,W,out):
    S,F=W.S,W.F;mesh=U.load_asset(p['destination']+'/SM_BeachStonePatch');rows=[]
    for lod in range(3):
        d=mesh.get_static_mesh_description(lod);S.require(d,'Native description required');triangles=[]
        for index in range(d.get_triangle_count()):
            t=U.TriangleID(id_value=index);S.require(d.is_triangle_valid(t),'Dense triangles required');corners=[]
            for c in d.get_triangle_vertex_instances(t):
                v=d.get_vertex_position(d.get_vertex_instance_vertex(c));uv=d.get_vertex_instance_uv(c,0);corners.append([v.x,v.y,v.z,uv.x,uv.y])
            triangles.append(corners)
        v,indices,n,uv,tangents=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,0)
        render=dict(indices=list(indices),vertices=[[a.x,a.y,a.z,b.x,b.y,b.z,c.x,c.y] for a,b,c in zip(v,n,uv)])
        colours={}
        for kind in ['SOURCE_MODEL','RENDER_DATA']:
            dynamic=U.new_object(U.DynamicMesh);request=U.GeometryScriptMeshReadLOD(lod_type=getattr(U.GeometryScriptLODType,kind),lod_index=lod)
            dynamic,outcome=U.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(mesh,dynamic,U.GeometryScriptCopyMeshFromAssetOptions(),request,False)
            S.require(outcome==U.GeometryScriptOutcomePins.SUCCESS,'Colour copy failed')
            dynamic,positions,gaps=U.GeometryScript_MeshQueries.get_all_vertex_positions(dynamic,False)
            dynamic,colors,valid,color_gaps=U.GeometryScript_VertexColors.get_mesh_per_vertex_colors(dynamic,False)
            S.require(valid and not gaps and not color_gaps,'Complete colour stream required')
            xyz=U.GeometryScript_List.convert_vector_list_to_array(positions);col=U.GeometryScript_List.convert_color_list_to_array(colors)
            S.require(len(xyz)==len(col),'Colour position lengths differ')
            colours[kind]=[[a.x,a.y,a.z,b.r,b.g,b.b,b.a] for a,b in zip(xyz,col)]
        rows.append(dict(lod=lod,source_triangles=triangles,render=render,colours=colours))
    file=out/'readback.json.gz';F.world_file(file,dict(lods=rows));return dict(file=str(file),sha256=S.sha(file))

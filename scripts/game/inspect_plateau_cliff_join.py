"""Blender MCP: inspect shared cliff/plateau edges and exposed shelf profiles."""
from pathlib import Path
import hashlib,json
import bpy,bmesh,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/continuation/cliff-mass-v49/CliffMass.blend'
PLATEAU=ROOT/'artifacts/environment/lagoon-reshape-v1/LagoonReshape.blend'

def main():
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()=='ab1a6341b6902f4445abb5567d0d5b67ce448a4a6bfb607559fc13418680e0f7'
    assert hashlib.sha256(PLATEAU.read_bytes()).hexdigest()=='ce5d3d8bb1fade00d722bfd34b61cc5261be2aaea8084495796ee2fdf3f0423a'
    with bpy.data.libraries.load(str(PLATEAU),link=False) as (src,dst):
        dst.objects=['SM_NAV_Plateau_L','SM_NAV_Plateau_R']
    for obj in dst.objects:bpy.context.scene.collection.objects.link(obj)
    names=['SM_CliffMass_EntranceUpper','SM_NAV_Plateau_L','SM_NAV_Plateau_R']
    meshes={};rows={}
    for name in names:
        obj=bpy.data.objects[name];m=obj.data
        assert np.max(np.abs(np.asarray(obj.matrix_world)-np.eye(4)))<1e-8
        vertices=np.array([v.co[:] for v in m.vertices]);faces=[p.vertices[:] for p in m.polygons]
        bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table();bm.verts.index_update()
        boundary=sorted({v.index for e in bm.edges if e.is_boundary for v in e.verts});bm.free()
        tree=BVHTree.FromPolygons(vertices.tolist(),faces,all_triangles=True)
        meshes[name]=(obj,vertices,boundary,tree)
        rows[name]=dict(vertices=len(vertices),triangles=len(faces),boundary_vertices=len(boundary),bounds=[vertices.min(0).tolist(),vertices.max(0).tolist()])
    joins=[]
    for name,(obj,vertices,boundary,tree) in meshes.items():
        for other,(_,_,_,target) in meshes.items():
            if name==other:continue
            samples=[]
            for i in boundary:
                v=vertices[i]
                if not (-385<v[1]<-260 and 10<v[2]<42):continue
                point,normal,face,distance=target.find_nearest(Vector(v))
                if distance<.02:samples.append(dict(vertex=i,point=v.tolist(),distance_m=distance))
            joins.append(dict(source=name,target=other,matched_boundary_vertices=len(samples),samples=samples))
    profiles=[]
    for x in [-160,-145,-130,-124,-120,-110,110,117,122,126,135,145,155,170,190]:
        samples=[]
        for z in np.arange(10,42.01,.5):
            hits=[]
            for name,(obj,_,_,_) in meshes.items():
                hit,point,normal,face=obj.ray_cast(Vector((x,-450,float(z))),Vector((0,1,0)),distance=220)
                if hit:hits.append(dict(mesh=name,point=list(point),normal=list(normal),face=face))
            if hits:samples.append(dict(z=float(z),hits=sorted(hits,key=lambda h:h['point'][1])))
        profiles.append(dict(x=x,samples=samples))
    # Vertical rays locate actual tree-supporting roofs around the visible blades.
    roofs=[]
    for x in [110,117,122,126,135,145,155,170]:
        for y in [-318,-314,-310,-306,-302,-298,-294,-290,-280,-270]:
            hits=[]
            for name,(obj,_,_,_) in meshes.items():
                hit,point,normal,face=obj.ray_cast(Vector((x,y,80)),Vector((0,0,-1)),distance=80)
                if hit:hits.append(dict(mesh=name,point=list(point),normal=list(normal),face=face))
            if hits:roofs.append(dict(x=x,y=y,hits=sorted(hits,key=lambda h:-h['point'][2])))
    result=dict(result='PLATEAU_CLIFF_JOIN_INSPECTION',source=str(SOURCE.relative_to(ROOT)),plateau_source=str(PLATEAU.relative_to(ROOT)),meshes=rows,joins=joins,front_profiles=profiles,roof_samples=roofs,scope='Read-only source geometry, shared edge proximity and horizontal/vertical rays. No mesh authoring, native mutation or visual acceptance.')
    out=ROOT/'gates/environment-art-next/plateau50-source-inspection.json';assert not out.exists()
    out.write_text(json.dumps(result,indent=2)+'\n')
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
    return dict(result=result['result'],meshes=rows,joins=[{k:v for k,v in row.items() if k!='samples'} for row in joins],profiles=len(profiles),roof_samples=len(roofs))

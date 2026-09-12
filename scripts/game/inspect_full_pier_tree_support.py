"""Read-only native triangle contacts under the two source-overlapping tree roots."""
import unreal as U
import math

def main(B,p,r,out):
    from importlib.util import spec_from_file_location,module_from_spec
    spec=spec_from_file_location('_tree_contact_math',B.ROOT/'scripts/game/inspect_pier_cliff_contact.py');helper=module_from_spec(spec);spec.loader.exec_module(helper)
    sub,dot,cross,xyz=helper.sub,helper.dot,helper.cross,helper.xyz
    tree=U.load_object(None,B.S.MAP+'.L_IslandJourney_V1:PersistentLevel.BP_VegHISM_C_75.HISM')
    rows=[]
    for index in [5,8]:
        pose=tree.get_instance_transform(index,True);root=pose.translation
        row=dict(index=index,root_cm=xyz(root),tree_bounds=str(tree.static_mesh.get_bounding_box()),contacts=[])
        start=U.Vector(root.x,root.y,6500);end=U.Vector(root.x,root.y,-5000)
        for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
            if not isinstance(actor,U.StaticMeshActor):continue
            c=actor.static_mesh_component;mesh=c.static_mesh
            if not mesh or not c.is_visible() or c.hidden_in_game or not any(x in mesh.get_name() for x in ['Cliff','Plateau','Limestone']):continue
            transform=c.get_world_transform();a=xyz(transform.inverse_transform_location(start));b=xyz(transform.inverse_transform_location(end));box=mesh.get_bounding_box()
            if not box.min.x<=a[0]<=box.max.x or not box.min.y<=a[1]<=box.max.y:continue
            direction=sub(b,a);closest=None
            for section in range(mesh.get_num_sections(0)):
                vertices,indices,*_=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section);vs=[xyz(v) for v in vertices]
                for i in range(0,len(indices),3):
                    v0,v1,v2=[vs[indices[i+j]] for j in range(3)];e1=sub(v1,v0);e2=sub(v2,v0);h=cross(direction,e2);det=dot(e1,h)
                    if abs(det)<1e-12:continue
                    s=sub(a,v0);u=dot(s,h)/det
                    if u<0 or u>1:continue
                    q=cross(s,e1);v=dot(direction,q)/det
                    if v<0 or u+v>1:continue
                    t=dot(e2,q)/det
                    if 0<=t<=1 and (closest is None or t<closest):closest=t
            if closest is not None:row['contacts'].append(dict(actor=actor.get_path_name(),mesh=mesh.get_path_name(),z_cm=6500-11500*closest))
        row['contacts'].sort(key=lambda v:-v['z_cm']);rows.append(row)
    r['tree_support']=rows
    if p.get('trees_bound'):
        for row in rows:
            B.S.require(row['contacts'] and abs(row['contacts'][0]['z_cm']-row['root_cm'][2]-2)<.25,'Tree root grounded two centimetres into current render surface')
        r['tree_grounding_verified']=True

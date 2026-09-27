"""Deterministic solid geometry and part bookkeeping for Blender 5.2.

All dimensions are metres. Each registered mesh is one service-removable piece.
Boolean construction helpers are transient and never counted as service parts.
"""
import json
import math
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

TAU = math.tau
PARTS = {}
ASSEMBLIES = {}
MATERIALS = {}


def reset_registry():
    PARTS.clear()
    ASSEMBLIES.clear()
    MATERIALS.clear()


def frame(origin=(0, 0, 0), axis=(0, 0, 1), tangent=None):
    z = Vector(axis).normalized()
    x = Vector(tangent) if tangent is not None else Vector((1, 0, 0))
    if abs(x.normalized().dot(z)) > 0.98:
        x = Vector((0, 1, 0))
    x = (x - z * x.dot(z)).normalized()
    y = z.cross(x).normalized()
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector(origin)
    return m


def translated(m, v):
    return m @ Matrix.Translation(Vector(v))


def collection(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def assembly(part_id, label, parent=None, matrix=None):
    if part_id in ASSEMBLIES:
        return ASSEMBLIES[part_id]
    obj = bpy.data.objects.new(part_id, None)
    collection("Service assemblies").objects.link(obj)
    obj.empty_display_type = 'PLAIN_AXES'
    obj.empty_display_size = 0.025
    if parent:
        obj.parent = ASSEMBLIES[parent]
    obj.matrix_world = matrix or Matrix.Identity(4)
    obj["assembly_id"] = part_id
    obj["label"] = label
    ASSEMBLIES[part_id] = obj
    return obj


def make_materials(config):
    for name, cfg in config.items():
        mat = bpy.data.materials.new("WB_" + name)
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        shader = nodes.get("Principled BSDF")
        shader.inputs['Base Color'].default_value = (*cfg['color'], 1)
        shader.inputs['Metallic'].default_value = cfg['metallic']
        shader.inputs['Roughness'].default_value = cfg['roughness']
        tex = nodes.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = cfg['grain']
        tex.inputs['Detail'].default_value = 2
        coord = nodes.new('ShaderNodeTexCoord')
        links.new(coord.outputs['Object'], tex.inputs['Vector'])
        bump = nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = 0.30
        bump.inputs['Distance'].default_value = cfg['bump']
        links.new(tex.outputs['Fac'], bump.inputs['Height'])
        links.new(bump.outputs['Normal'], shader.inputs['Normal'])
        MATERIALS[name] = mat


def raw_mesh(name, vertices, faces, material=None, matrix=None):
    mesh = bpy.data.meshes.new(name + "_geometry")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection("Service parts").objects.link(obj)
    obj.matrix_world = matrix or Matrix.Identity(4)
    if material:
        obj.data.materials.append(MATERIALS[material])
    return obj


def register(obj, part_id, parent, label, material, remove=None,
             requires=(), process="machined", role="service_part", connectors=()):
    if part_id in PARTS:
        raise ValueError("Duplicate part ID: " + part_id)
    world = obj.matrix_world.copy()
    obj.name = part_id
    obj.parent = ASSEMBLIES[parent]
    obj.matrix_world = world
    obj["part_id"] = part_id
    obj["assembly_id"] = parent
    obj["label"] = label
    obj["material_role"] = material
    obj["manufacturing_process"] = process
    obj["service_role"] = role
    # Explicit vectors are in assembly space. By default follow the part's own Z
    # axis (the construction axis of shafts, valves, guides and fasteners).
    assembly_basis=ASSEMBLIES[parent].matrix_world.to_3x3()
    world_direction=(assembly_basis@Vector(remove)) if remove is not None else world.to_3x3().col[2]
    world_direction.normalize()
    obj["removal_vector_local"] = list((world.to_3x3().inverted()@world_direction).normalized())
    obj["removal_vector_in_assembly"] = list((assembly_basis.inverted()@world_direction).normalized())
    obj["remove_after"] = json.dumps(list(requires))
    obj["connectors"] = json.dumps(list(connectors))
    obj["assembled_matrix"] = [float(v) for row in world for v in row]
    obj["geometry_stage"] = "construction_review"
    PARTS[part_id] = obj
    return obj


def clean_mesh(obj):
    # Exact Boolean intersections can leave coincident vertices at shared seams.
    # This tolerance is 0.1 micrometres, far below the smallest authored clearance.
    bm=bmesh.new();bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7)
    bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=1e-8)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(obj.data);bm.free();obj.data.update()
    return obj


def finish(obj, bevel=0.00035, smooth=True):
    clean_mesh(obj)
    if bevel:
        b = obj.modifiers.new("Machined edge radius", 'BEVEL')
        b.width = bevel
        b.segments = 2
        b.limit_method = 'ANGLE'
        b.angle_limit = math.radians(28)
    if smooth:
        for p in obj.data.polygons:
            p.use_smooth = True
        obj.data.set_sharp_from_angle(angle=math.radians(35))
        n = obj.modifiers.new("Weighted surface normals", 'WEIGHTED_NORMAL')
        n.keep_sharp = True
        n.weight = 50
    return obj


def lathe(name, profile, material=None, matrix=None, segments=96, angle=TAU,
          phase=0.0, closed=True):
    """Revolve a closed (z,r) cross-section; supports a genuinely split ring."""
    full = abs(angle - TAU) < 1e-8
    columns = segments if full else segments + 1
    vertices, index = [], {}
    for i, (z,r) in enumerate(profile):
        for j in range(columns):
            if r < 1e-10 and j:
                index[i,j] = index[i,0]
            else:
                index[i,j] = len(vertices)
                vertices.append((r*math.cos(phase+angle*j/segments),
                                 r*math.sin(phase+angle*j/segments), z))
    faces = []
    rows = len(profile)
    for i in range(rows if closed else rows - 1):
        k = (i + 1) % rows
        for j in range(segments):
            j2 = (j + 1) % columns
            face = tuple(dict.fromkeys((index[i,j],index[i,j2],index[k,j2],index[k,j])))
            if len(face) > 2:
                faces.append(face)
    if not full and closed:
        # At the start angle the outward normal is -tangent; at the end it is
        # +tangent. Reversed caps can look closed but poison later Boolean unions.
        faces += [tuple(index[i,0] for i in range(rows)),
                  tuple(index[i,columns-1] for i in reversed(range(rows)))]
    return raw_mesh(name, vertices, faces, material, matrix)


def cylinder(name, radius, length, material=None, matrix=None, inner=0.0, segments=64):
    # Small axis radius avoids coincident vertices at the two cap centres.
    if inner > 0:
        return lathe(name, [(-length/2, radius), (length/2, radius),
                            (length/2, inner), (-length/2, inner)],
                     material, matrix, segments)
    verts = [(radius * math.cos(TAU*i/segments), radius*math.sin(TAU*i/segments), z)
             for z in (-length/2, length/2) for i in range(segments)]
    faces = [tuple(reversed(range(segments))), tuple(range(segments, segments*2))]
    faces += [(i, (i+1)%segments, (i+1)%segments+segments, i+segments)
              for i in range(segments)]
    return raw_mesh(name, verts, faces, material, matrix)


def box(name, size, material=None, matrix=None):
    x, y, z = [v/2 for v in size]
    verts = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),
             (-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    return raw_mesh(name, verts, [(3,2,1,0),(4,5,6,7),(0,1,5,4),
                                  (1,2,6,5),(2,3,7,6),(3,0,4,7)], material, matrix)


def rounded_plate(name,width,depth,thickness,corner,material=None,matrix=None,wall=None):
    def outline(w,d,r):
        pts=[]
        for cx,cy,start in [(w/2-r,d/2-r,0),(-w/2+r,d/2-r,math.pi/2),
                            (-w/2+r,-d/2+r,math.pi),(w/2-r,-d/2+r,3*math.pi/2)]:
            pts.extend((cx+r*math.cos(start+math.pi*j/12),cy+r*math.sin(start+math.pi*j/12)) for j in range(7))
        return pts
    outside=outline(width,depth,corner);n=len(outside)
    verts=[(x,y,z) for z in (-thickness/2,thickness/2) for x,y in outside]
    faces=[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
    if wall:
        inside=outline(width-2*wall,depth-2*wall,max(corner-wall,.0005))
        verts.extend((x,y,z) for z in (-thickness/2,thickness/2) for x,y in inside)
        for j in range(n):
            k=(j+1)%n
            faces.extend([(2*n+j,3*n+j,3*n+k,2*n+k),(j,2*n+j,2*n+k,k),
                          (n+j,n+k,3*n+k,3*n+j)])
    else:
        faces += [tuple(reversed(range(n))),tuple(range(n,n*2))]
    return raw_mesh(name,verts,faces,material,matrix)


def boolean(target, cutter, operation='DIFFERENCE'):
    bpy.context.view_layer.objects.active = target
    mod = target.modifiers.new("Foundry and machining", 'BOOLEAN')
    mod.operation = operation
    mod.solver = 'EXACT'
    mod.object = cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    clean_mesh(target)
    mesh = cutter.data
    bpy.data.objects.remove(cutter, do_unlink=True)
    if mesh.users == 0:
        bpy.data.meshes.remove(mesh)
    return target


def apply_bevel(obj, width, segments=3):
    bpy.context.view_layer.objects.active=obj
    b=obj.modifiers.new('Formed corner radius','BEVEL')
    b.width=width;b.segments=segments
    bpy.ops.object.modifier_apply(modifier=b.name)
    return obj


def drill(obj, position, axis, radius, length, parent_matrix=None):
    cutter = cylinder("_drill", radius, length,
                      matrix=(parent_matrix or Matrix.Identity(4)) @ frame(position, axis),
                      segments=32)
    return boolean(obj, cutter)


def sweep(name, points, radius, material=None, matrix=None, sides=12, cap=True):
    pts = [Vector(p) for p in points]
    vertices, faces = [], []
    previous_x = None
    for i, p in enumerate(pts):
        direction = pts[min(i+1,len(pts)-1)] - pts[max(0,i-1)]
        direction.normalize()
        m = frame(p, direction, previous_x)
        previous_x = Vector((m[0][0],m[1][0],m[2][0]))
        for j in range(sides):
            vertices.append(tuple(m @ Vector((radius*math.cos(TAU*j/sides),
                                               radius*math.sin(TAU*j/sides), 0))))
    for i in range(len(pts)-1):
        for j in range(sides):
            faces.append((i*sides+j, i*sides+(j+1)%sides,
                          (i+1)*sides+(j+1)%sides, (i+1)*sides+j))
    if cap:
        faces += [tuple(reversed(range(sides))), tuple((len(pts)-1)*sides+j for j in range(sides))]
    return raw_mesh(name, vertices, faces, material, matrix)


def spring(name, radius, wire, length, turns, material, matrix, phase=0):
    steps = int(turns * 48)
    points = []
    for i in range(steps+1):
        t = i/steps
        # End turns flatten for a real seating surface at both retainers.
        z = length * max(0, min(1, (t - 0.055) / 0.89))
        a = TAU*turns*t+phase
        points.append((radius*math.cos(a), radius*math.sin(a), z))
    return sweep(name, points, wire, material, matrix, sides=10)


def ribbon(name,points,width,thickness,material=None,matrix=None,width_axis=(0,0,1)):
    """Closed swept rectangular strip for formed springs and sheet-metal straps."""
    pts=[Vector(p) for p in points];vertices=[];faces=[];previous=Vector(width_axis)
    for i,p in enumerate(pts):
        direction=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        m=frame(p,direction,previous);previous=m.to_3x3().col[0]
        for x,y in ((-width/2,-thickness/2),(width/2,-thickness/2),
                    (width/2,thickness/2),(-width/2,thickness/2)):
            vertices.append(tuple(m@Vector((x,y,0))))
    for i in range(len(pts)-1):
        for j in range(4):faces.append((i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j))
    faces.extend([(3,2,1,0),tuple((len(pts)-1)*4+j for j in range(4))])
    return raw_mesh(name,vertices,faces,material,matrix)


def fastener(part_id, parent, matrix, radius=0.0038, length=0.025,
             kind='bolt', requires=(), head_radius=None):
    head_radius = head_radius or radius*1.65
    if kind == 'nut':
        obj = cylinder(part_id, head_radius, radius*1.5, 'polished_steel', matrix, segments=6)
        # Across-flats geometry belongs to the outside, not the threaded bore.
        boolean(obj,cylinder('_nut_round_bore',radius*.88,radius*3,matrix=matrix,segments=48))
    elif kind == 'washer':
        obj = cylinder(part_id, radius*2.0, radius*0.28, 'polished_steel', matrix,
                       inner=radius*1.08, segments=40)
    else:
        obj = cylinder(part_id,head_radius,radius*1.1,'polished_steel',
                       translated(matrix,(0,0,radius*0.55)),segments=6)
        # Shaft remains cylindrical and the head hexagonal in the final solid.
        shaft = cylinder('_bolt_shank', radius, length,
                         matrix=translated(matrix,(0,0,-length/2)))
        boolean(obj, shaft, 'UNION')
    register(obj,part_id,parent,kind.replace('_',' ').title(),'polished_steel',
             requires=requires,process='forged and threaded',role='fastener')
    return finish(obj,bevel=radius*0.055)


def export_manifest(path, extra=None):
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    records=[]
    for pid,obj in sorted(PARTS.items()):
        evaluated=obj.evaluated_get(depsgraph)
        mesh=evaluated.to_mesh()
        mesh.calc_loop_triangles()
        records.append({"id":pid,"label":obj['label'],"assembly":obj['assembly_id'],
                        "material":obj['material_role'],"process":obj['manufacturing_process'],
                        "role":obj['service_role'],"triangles":len(mesh.loop_triangles),
                        "shared_geometry_template":obj.get('shared_geometry_template_id'),
                        "vertices":len(mesh.vertices),"dimensions_m":list(obj.dimensions),
                        "assembled_matrix":list(obj['assembled_matrix']),
                        "remove_vector_local":list(obj['removal_vector_local']),
                        "remove_vector_in_assembly":list(obj['removal_vector_in_assembly']),
                        "remove_vector_world":list(obj.matrix_world.to_3x3()@Vector(obj['removal_vector_local'])),
                        "remove_after":json.loads(obj['remove_after']),
                        "connectors":json.loads(obj['connectors'])})
        evaluated.to_mesh_clear()
    missing=sorted({d for r in records for d in r['remove_after'] if d not in PARTS})
    payload={"schema":1,"units":"metres","stage":"construction_review",
             "part_count":len(records),"triangles":sum(p['triangles'] for p in records),
             "assemblies":[{"id":k,"label":v['label'],"parent":v.parent.name if v.parent else None}
                           for k,v in sorted(ASSEMBLIES.items())],
             "parts":records,"unresolved_service_dependencies":missing, **(extra or {})}
    Path(path).write_text(json.dumps(payload,indent=2),encoding='utf-8')
    return {k:v for k,v in payload.items() if k not in ('parts','assemblies')}

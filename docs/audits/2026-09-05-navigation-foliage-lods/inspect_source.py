"""Read-only Blender source inspection for the separate retained-prototype LOD pass."""
from pathlib import Path
import hashlib,json,collections
import bpy,numpy as np
HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/'2026-09-05-navigation-foliage'
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def inspect():
    p=json.loads((SOURCE/'runtime-profile.json').read_text());assert sha(SOURCE/'runtime-profile.json')=='04af09063cc57c1de7de95e0381dd1d598ad003a919c9ae85eead6797ba943e1'
    assert Path(bpy.data.filepath)==SOURCE/p['source_blend'] and not bpy.data.is_dirty
    assert sha(SOURCE/p['source_blend'])==p['source_blend_sha256']
    rows=[]
    for row in p['batches']:
        obj=bpy.data.objects[row['prototype_id']];mesh=obj.data;mesh.calc_loop_triangles();v=np.array([x.co[:] for x in mesh.vertices],dtype=np.float32)
        source=np.load(SOURCE/'prototypes'/(obj.name+'.npz'));assert np.array_equal(v,source['verts'])
        parent=list(range(len(v)))
        def find(a):
            while a!=parent[a]:parent[a]=parent[parent[a]];a=parent[a]
            return a
        for edge in mesh.edges:
            a,b=[find(int(i)) for i in edge.vertices];parent[b]=a
        components=collections.defaultdict(lambda:{'triangles':0,'materials':set()})
        for triangle in mesh.loop_triangles:
            component=components[find(triangle.vertices[0])];component['triangles']+=1;component['materials'].add(triangle.material_index)
        rows.append({'id':obj.name,'vertices':len(v),'triangles':len(mesh.loop_triangles),'components':len(components),
            'component_triangle_histogram':dict(collections.Counter(x['triangles'] for x in components.values())),
            'component_mixed_materials':sum(len(x['materials'])>1 for x in components.values()),
            'slots':[m.name for m in mesh.materials],'uv_channels':[u.name for u in mesh.uv_layers],
            'bounds_m':[v.min(0).tolist(),v.max(0).tolist()]})
    fields={x.identifier:x.description for x in bpy.types.DecimateModifier.bl_rna.properties if x.identifier in ('ratio','vertex_group','vertex_group_factor','invert_vertex_group','use_collapse_triangulate','delimit')}
    result={'schema':1,'source_blend_sha256':p['source_blend_sha256'],'source_profile_sha256':sha(SOURCE/'runtime-profile.json'),
        'blender_version':bpy.app.version_string,'prototypes':rows,'decimate_rna':fields,'source_dirty':bpy.data.is_dirty,'inspector_sha256':sha(__file__)}
    path=HERE/'source-inspection.json';assert not path.exists();path.write_text(json.dumps(result,indent=2)+'\n')
    return {'prototypes':len(rows),'examples':rows[:1]+rows[6:7]+rows[12:13]+rows[18:19],'decimate_rna':fields,'source_dirty':bpy.data.is_dirty}

import bpy,json
from pathlib import Path
H=Path(__file__).parent
def main():
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data
 r=dict(blender_version=bpy.app.version_string,attributes=[dict(name=a.name,domain=a.domain,type=a.data_type,length=len(a.data)) for a in m.attributes],modifiers=[dict(name=x.name,type=x.type) for x in o.modifiers],shape_keys=bool(m.shape_keys),normal_set_doc=m.normals_split_custom_set.__doc__,dirty=bpy.data.is_dirty,library=str(m.library))
 bpy.context.view_layer.update();m.update();r['after_update_normal']=m.corner_normals[9065534].vector[:]
 (H/'normal-api.json').write_text(json.dumps(r,indent=2));return r

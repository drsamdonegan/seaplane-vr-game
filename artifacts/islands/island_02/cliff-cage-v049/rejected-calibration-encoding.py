"""Store fixed corner normals using Blender's full precision normal attribute."""
import bpy,numpy as np

def repair(mesh,v,f,uv,wanted,smooth,roles,sharp,selected):
 target=wanted.astype(float);target/=np.linalg.norm(target,axis=-1)[...,None]
 attr=mesh.attributes.get('custom_normal')
 prior_type=attr.data_type if attr else None
 if attr:mesh.attributes.remove(attr)
 attr=mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER');attr.data.foreach_set('vector',target.astype(np.float32).ravel());mesh.update()
 cn=np.empty(len(f)*9,np.float32);mesh.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3,3);actual=cn.astype(float);actual/=np.linalg.norm(actual,axis=-1)[...,None];error=np.degrees(np.arccos(np.clip(np.einsum('ijk,ijk->ij',actual,target),-1,1)))
 report=dict(rounds=[],corner_rotations=[],maximum_smooth_encoding_error_degrees=float(error[selected].max()),maximum_all_corner_error_degrees=float(error.max()),target_unchanged=True,geometry_and_corner_order_unchanged=True,blender_version=bpy.app.version_string,prior_attribute_type=prior_type,normal_attribute_type=attr.data_type,normal_attribute_domain=attr.domain)
 assert error.max()<.1,report
 return mesh,f,uv,wanted,cn,report

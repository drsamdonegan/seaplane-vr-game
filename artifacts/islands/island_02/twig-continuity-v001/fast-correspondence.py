"""Exact-position cyclic triangle bijection, with strict fallback for duplicate triangles."""
import numpy as np
from tree_triangle_correspondence import match_triangles as general_match
def match_triangles(expected,observed):
 a=np.asarray(expected).reshape(-1,3,8);b=np.asarray(observed).reshape(-1,3,8);assert a.shape==b.shape and np.isfinite(a).all() and np.isfinite(b).all()
 def canonical(x):
  first=np.lexsort((x[:,:,2],x[:,:,1],x[:,:,0]),axis=1)[:,0];q=x[np.arange(len(x))[:,None],(first[:,None]+np.arange(3))%3];xyz=q[:,:,:3].reshape(-1,9);order=np.lexsort(tuple(xyz[:,i] for i in range(8,-1,-1)));return q[order]
 a=canonical(a);b=canonical(b)
 if not np.array_equal(a[:,:,:3],b[:,:,:3]):return general_match(expected,observed)
 dup=np.all(a[1:,:,:3]==a[:-1,:,:3],axis=(1,2));duplicate=np.zeros(len(a),dtype=bool);duplicate[:-1]|=dup;duplicate[1:]|=dup;plain=~duplicate
 uv=float(np.abs(a[plain,:,3:5]-b[plain,:,3:5]).max(initial=0));an=np.linalg.norm(a[:,:,5:],axis=2);bn=np.linalg.norm(b[:,:,5:],axis=2);assert an.min()>1e-6 and bn.min()>1e-6;angles=np.degrees(np.arccos(np.clip(np.sum(a[:,:,5:]/an[:,:,None]*b[:,:,5:]/bn[:,:,None],axis=2),-1,1)));normal=float(angles[plain].max(initial=0));assert uv<.0001 and normal<1.0,(uv,normal)
 if duplicate.any():
  result=general_match(a[duplicate].reshape(-1,8),b[duplicate].reshape(-1,8));assert result['result']=='ORIENTED_TRIANGLE_BIJECTION_PASS' and result['winding']=='preserved';uv=max(uv,result['maximum_uv_error']);normal=max(normal,result['maximum_normal_angle_deg'])
 return dict(result='ORIENTED_TRIANGLE_BIJECTION_PASS',winding='preserved',triangles=len(a),maximum_position_error_cm=0.,maximum_uv_error=uv,maximum_normal_angle_deg=normal,duplicate_position_triangles_checked_separately=int(duplicate.sum()),zero_source_normal_corners=0,zero_native_normal_corners=0,method='Exact positions; cyclic corners; sorted oriented triangle multiplicities; UV and normal comparison for every corner')

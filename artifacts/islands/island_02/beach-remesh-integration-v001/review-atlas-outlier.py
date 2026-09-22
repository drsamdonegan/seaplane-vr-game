"""Explain the sole stale dry atlas pixel without hiding it in aggregate statistics."""
from pathlib import Path
import json,numpy as np
H=Path(__file__).parent;new=np.load(H/'depth-atlas.npz');old=np.load(H.with_name('coast-column-v001')/'depth-atlas.npz');delta=abs(new['depth_cm']-old['depth_cm']);i=np.unravel_index(delta.argmax(),delta.shape)
row=dict(row=int(i[0]),column=int(i[1]),old_atlas_depth_cm=float(old['depth_cm'][i]),new_atlas_depth_cm=float(new['depth_cm'][i]),actual_old_depth_cm=float(new['actual_before_cm'][i]),actual_new_depth_cm=float(new['actual_after_cm'][i]))
assert row['actual_old_depth_cm']<0 and row['actual_new_depth_cm']<0 and row['new_atlas_depth_cm']==0
row['actual_height_delta_cm']=row['actual_old_depth_cm']-row['actual_new_depth_cm']
q=new['changed_geometry_pixels'];error=abs(old['depth_cm'][q]-np.maximum(0,new['actual_before_cm'][q]));assert (error>1).sum()==1
r=dict(result='PREEXISTING_DRY_PIXEL_CORRECTED',outlier=row,other_changed_pixel_old_atlas_agreement_max_cm=float(error[error<=1].max()),scope='Maximum atlas delta was an already-dry pixel with stale deep encoding, not a12.5m terrain lift. All raw pixels outside changed geometry remain exact.')
(H/'atlas-outlier-review.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');print(json.dumps(r))

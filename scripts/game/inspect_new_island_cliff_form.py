"""Read-only V25 cliff topology/material survey for reference-led wall replacement."""
from pathlib import Path
import hashlib,json,os
import bpy
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
OUT=Path('D:/SeaplaneVR-Authoring/new-island/aaa03-cliff-form-source-1')
SOURCE=ROOT/'artifacts/islands/island_02/massing-v025/DriftwoodCove_Massing.blend'
EXPECTED='b756410f467748b1b5a05b5d808e20894da01af48c8399b4199b7dd1357d6839'


def main():
    assert not bpy.data.is_dirty and hashlib.sha256(SOURCE.read_bytes()).hexdigest()==EXPECTED
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and len(bpy.data.objects)==18
    rows=[]
    for obj in sorted(bpy.data.objects,key=lambda o:o.name):
        assert obj.type=='MESH'
        m=obj.data;m.calc_loop_triangles()
        xyz=np.asarray([tuple(v.co) for v in m.vertices])*[1,-1,1]
        faces=np.asarray([tuple(reversed(t.vertices)) for t in m.loop_triangles],dtype=np.int32)
        roles=np.asarray([t.material_index for t in m.loop_triangles],dtype=np.int32)
        names=[mat.name.removeprefix('Island02_') for mat in m.materials]
        pts=xyz[faces];cross=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]);area=np.linalg.norm(cross,axis=1)
        assert (area>1e-12).all()
        normals=cross/area[:,None];centres=pts.mean(1);radial=centres[:,:2]-[0,161.16]
        radius=np.linalg.norm(radial,axis=1);facing=(normals[:,:2]*radial/np.maximum(radius[:,None],1e-8)).sum(1)
        inner=(facing<-.4)&(roles==names.index('rock'))&(centres[:,2]>2.4)&(radius<105)
        grid_count=145*232
        grid=xyz[:grid_count].reshape(145,232,3) if obj.name.startswith('SM_Island02_Sector_') and len(xyz)>=grid_count else None
        facts=dict(name=obj.name,vertices=len(xyz),triangles=len(faces),materials=names,inner_rock_faces=int(inner.sum()),
            inner_z_range=[float(centres[inner,2].min()),float(centres[inner,2].max())] if inner.any() else None,
            inner_radius_range=[float(radius[inner].min()),float(radius[inner].max())] if inner.any() else None)
        if grid is not None:
            wall=grid[:,4:132];dz=np.diff(wall[:,:,2],axis=1)
            theta=np.unwrap(np.arctan2(wall[:,:,1]-161.16,wall[:,:,0]),axis=1)
            facts['inherited_grid']=dict(min_dz=float(dz.min()),max_dz=float(dz.max()),
                angle_span_per_column_degrees=np.degrees(np.ptp(theta,axis=1)).tolist(),
                max_column_height_m=float(wall[:,:,2].max()))
        dest=OUT/(obj.name+'.npz');assert not dest.exists()
        np.savez_compressed(dest,vertices_m=xyz,triangles=faces,material_indices=roles,face_normals=normals,inner_faces=inner)
        facts.update(arrays=str(dest),arrays_sha256=hashlib.sha256(dest.read_bytes()).hexdigest());rows.append(facts)
    assert not bpy.data.is_dirty and hashlib.sha256(SOURCE.read_bytes()).hexdigest()==EXPECTED
    result=dict(result='CLIFF_FORM_SOURCE_INSPECTED',pid=os.getpid(),source=str(SOURCE),source_sha256=EXPECTED,dirty=False,rows=rows)
    (OUT/'inspection.json').write_text(json.dumps(result,indent=2)+'\n')
    return dict(result=result['result'],pid=result['pid'],meshes=len(rows),inner_faces=sum(r['inner_rock_faces'] for r in rows),dirty=False)

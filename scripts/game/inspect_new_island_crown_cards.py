"""Read-only assessment of whether natural leaf polygons admit simple UV cards."""
from pathlib import Path
import hashlib,json
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/islands/island_02/crown-prototype-v002/DriftwoodCove_DenseCrown.blend'

def main():
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
    rows=[]
    for lod in range(4):
        obj=bpy.data.objects['SM_Island02_Crown_A'+(f'_LOD{lod}' if lod else '')]
        mesh=obj.data;errors=[];angles=[];counts=[];ranks=[]
        for face in mesh.polygons:
            if face.material_index!=1:continue
            xyz=np.asarray([tuple(mesh.vertices[i].co) for i in face.vertices])
            uv=np.asarray([tuple(mesh.uv_layers.active.data[i].uv) for i in face.loop_indices])
            normals=np.asarray([tuple(mesh.corner_normals[i].vector) for i in face.loop_indices])
            basis=np.column_stack([uv,np.ones(len(uv))]);fit,_,rank,_=np.linalg.lstsq(basis,xyz,rcond=None)
            errors.append(float(np.max(np.linalg.norm(basis@fit-xyz,axis=1))))
            angles.append(float(np.degrees(np.arccos(np.clip(normals@normals[0],-1,1))).max()))
            counts.append(len(xyz));ranks.append(rank)
        rows.append(dict(lod=lod,leaf_faces=len(errors),leaf_vertices=int(sum(counts)),
            corners_distribution={str(k):int(v) for k,v in zip(*np.unique(counts,return_counts=True))},
            position_fit_error_m={str(p):float(np.percentile(errors,p)) for p in (50,95,99,100)},
            normal_spread_deg={str(p):float(np.percentile(angles,p)) for p in (50,95,99,100)},min_rank=int(min(ranks))))
    return dict(source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),dirty=bpy.data.is_dirty,lods=rows)

"""Compact mesh interchange between host python (numpy/skimage) and Blender."""
import numpy as np, os

def save_npz(path, verts, faces, **attrs):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.savez_compressed(path, verts=verts.astype(np.float32),
                        faces=faces.astype(np.int32), **attrs)
    return path

def load_npz(path):
    d = np.load(path)
    return {k: d[k] for k in d.files}

def vertex_normals(verts, faces):
    n = np.zeros_like(verts)
    v0 = verts[faces[:, 0]]; v1 = verts[faces[:, 1]]; v2 = verts[faces[:, 2]]
    fn = np.cross(v1 - v0, v2 - v0)
    for i in range(3):
        np.add.at(n, faces[:, i], fn)
    ln = np.linalg.norm(n, axis=1, keepdims=True)
    return n / np.maximum(ln, 1e-9)

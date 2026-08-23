"""Fast in-Blender rebuild of the fit geometry from a parameter dict."""
import bpy, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
from island_field import IslandField
import seabed as SB

FIT = "NOEXPORT_FitClip"


def fast_mesh(name, verts, faces):
    me = bpy.data.meshes.new(name)
    nv, nf = len(verts), len(faces)
    me.vertices.add(nv)
    me.vertices.foreach_set("co", np.ascontiguousarray(verts, np.float32).ravel())
    me.loops.add(nf*3)
    me.loops.foreach_set("vertex_index", np.ascontiguousarray(faces, np.int32).ravel())
    me.polygons.add(nf)
    me.polygons.foreach_set("loop_start", np.arange(nf, dtype=np.int32)*3)
    me.update(calc_edges=True)
    return me


def rebuild_fit(P, seed, voxel=2.2, seabed_cell=3.0, waterline=0.0, collection=None):
    """(island + beach/seabed) clipped to z >= waterline, as one mesh named FIT."""
    f = IslandField(P=P, seed=seed, voxel=voxel, verbose=False)
    F = f.build_clipped(waterline=waterline)
    v, tri = f.mesh(F)

    sv, sf, _ = SB.build(P=P, seed=seed, cell=seabed_cell, half=200.0)
    keep = sv[:, 2] >= waterline
    fk = keep[sf].all(1)
    sf = sf[fk]
    if len(sf):
        used = np.unique(sf)
        remap = -np.ones(len(sv), np.int32); remap[used] = np.arange(len(used))
        sv2 = sv[used]; sf2 = remap[sf]
        tri = np.concatenate([tri, sf2 + len(v)])
        v = np.concatenate([v, sv2])

    old = bpy.data.objects.get(FIT)
    if old:
        me_old = old.data
        bpy.data.objects.remove(old, do_unlink=True)
        if me_old and me_old.users == 0: bpy.data.meshes.remove(me_old)
    me = fast_mesh(FIT, v, tri)
    ob = bpy.data.objects.new(FIT, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    return ob, len(v), len(tri)

"""Bake source twig UV coverage into an efficient card atlas in Blender MCP."""
from pathlib import Path
import hashlib, json
import bpy
import numpy as np


def bake(mesh, cards, source, out, size=4096, cell=512, padding=8):
    out.mkdir(parents=True)
    mesh.calc_loop_triangles()
    layer = mesh.uv_layers.active.data
    triangles = {}
    for tri in mesh.loop_triangles:
        triangles.setdefault(tri.polygon_index, []).append([tuple(layer[i].uv) for i in tri.loops])
    unique, keys = {}, []
    for card in cards:
        tris = np.asarray([t for f in card['source_faces'] for t in triangles[f]])
        key = hashlib.sha256(np.round(tris, 6).tobytes()).hexdigest()
        if key not in unique:
            unique[key] = {'triangles': tris, 'index': len(unique)}
        keys.append(key)
    assert len(unique) == 27 and len(unique) <= (size//cell)**2
    sources, atlases = {}, {}
    for kind, suffix in [('Base', 'diff'), ('Normal', 'nor_gl'), ('Rough', 'rough'), ('Alpha', 'alpha')]:
        path = source / ('pine_tree_01_twig_'+suffix+'_1k.png')
        image = bpy.data.images.load(str(path), check_existing=False)
        # Preserve encoded source texels. Unreal separately interprets Base as sRGB.
        image.colorspace_settings.name = 'Non-Color'
        pixels = np.empty(len(image.pixels), dtype=np.float32)
        image.pixels.foreach_get(pixels)
        sources[kind] = pixels.reshape(image.size[1], image.size[0], 4)
        atlases[kind] = np.zeros((size, size, 4), dtype=np.float32)
        atlases[kind][:, :, 3] = 1
    inner = cell-2*padding
    facts = []
    for key, row in unique.items():
        tris = row['triangles']
        low, high = tris.min((0, 1)), tris.max((0, 1))
        pixel_tris = (tris-low)/(high-low)*inner
        covered = np.zeros((inner, inner), dtype=bool)
        for tri in pixel_tris:
            lo = np.maximum(0, np.floor(tri.min(0)).astype(int))
            hi = np.minimum(inner, np.ceil(tri.max(0)).astype(int))
            if np.any(hi <= lo):
                continue
            yy, xx = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]]
            a, b, c = tri
            ab, ac = b-a, c-a
            den = ab[0]*ac[1]-ab[1]*ac[0]
            if abs(den) < 1e-10:
                continue
            dx, dy = xx+.5-a[0], yy+.5-a[1]
            u, v = (dx*ac[1]-dy*ac[0])/den, (ab[0]*dy-ab[1]*dx)/den
            covered[lo[1]:hi[1], lo[0]:hi[0]] |= (u >= -1e-7) & (v >= -1e-7) & (u+v <= 1.0000001)
        yy, xx = np.mgrid[:inner, :inner]
        uvx = (xx+.5)/inner*(high[0]-low[0])+low[0]
        uvy = (yy+.5)/inner*(high[1]-low[1])+low[1]
        pixels = {kind: image[(uvy*image.shape[0]).astype(int).clip(0, image.shape[0]-1),
                                     (uvx*image.shape[1]).astype(int).clip(0, image.shape[1]-1)].copy()
                  for kind, image in sources.items()}
        alpha = pixels['Alpha'][:, :, 0] * covered
        excluded = int(((pixels['Alpha'][:, :, 0] >= .33) & ~covered).sum())
        visible = alpha >= .33
        assert visible.any(), 'Source twig footprint has no visible pixels'
        origin = np.asarray([row['index'] % (size//cell), row['index']//(size//cell)])*cell
        tile_x, tile_y = origin+padding
        for kind, pixels_here in pixels.items():
            if kind == 'Alpha':
                pixels_here[:, :, :3] = alpha[:, :, None]
                fill = np.asarray([0, 0, 0, 1], dtype=np.float32)
            else:
                fill = pixels_here[visible].mean(0)
                if kind == 'Normal':
                    fill = np.asarray([.5, .5, 1, 1], dtype=np.float32)
                # Transparent gutters carry plausible nearby colour, avoiding white mip fringes.
                pixels_here[~visible] = fill
            pixels_here[:, :, 3] = 1
            atlases[kind][origin[1]:origin[1]+cell, origin[0]:origin[0]+cell] = fill
            atlases[kind][tile_y:tile_y+inner, tile_x:tile_x+inner] = pixels_here
        row.update(low=low, high=high, origin=origin+padding)
        facts.append({'key': key, 'tile': row['index'], 'source_triangles': len(tris), 'source_uv_low': low.tolist(),
                      'source_uv_high': high.tolist(), 'covered_pixels': int(covered.sum()), 'visible_pixels': int(visible.sum()),
                      'excluded_opaque_pixels': excluded,
                      'new_opaque_pixels_outside_source': int(((alpha >= .33) & ~covered).sum())})
    for card, key in zip(cards, keys):
        row = unique[key]
        uv = (np.asarray(card['uvs'])-row['low'])/(row['high']-row['low'])*inner+row['origin']
        card['uvs'] = (uv/size).tolist()
    files = {}
    for kind, pixels in atlases.items():
        image = bpy.data.images.new('PineCardAtlas_'+kind, width=size, height=size, alpha=False, float_buffer=False)
        image.colorspace_settings.name = 'Non-Color'
        image.pixels.foreach_set(pixels.ravel())
        image.filepath_raw = str(out/('T_Pine_Leaves_'+kind+'.png'))
        image.file_format = 'PNG'
        image.save()
        files[Path(image.filepath_raw).name] = hashlib.sha256(Path(image.filepath_raw).read_bytes()).hexdigest()
    result = {'size': size, 'cell': cell, 'padding': padding, 'tiles': facts, 'files': files,
              'source_colour_encoding_preserved': True, 'coverage_rule': 'original UV triangle union times original alpha',
              'new_opaque_pixels_outside_source': sum(row['new_opaque_pixels_outside_source'] for row in facts)}
    (out/'atlas-manifest.json').write_text(json.dumps(result, indent=2)+'\n')
    return result

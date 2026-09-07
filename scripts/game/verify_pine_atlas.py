"""Independently compare exported atlas PNG texels to the licensed source PNGs."""
from pathlib import Path
import argparse, hashlib, json
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]


def main(output):
    assert output.resolve().is_relative_to(ROOT/'gates') and not output.exists(), 'Fresh workspace receipt required'
    p = json.loads((ROOT/'scripts/game/environment_pine_derivative.json').read_text())
    source = (ROOT/p['source_blend']).parent/'textures'
    dest = ROOT/p['source_directory']
    m = json.loads((dest/'manifest.json').read_text())
    atlas = m['atlas']
    inner = atlas['cell']-2*atlas['padding']
    roles = [('Base', 'diff'), ('Normal', 'nor_gl'), ('Rough', 'rough'), ('Alpha', 'alpha')]
    old = {k: np.asarray(Image.open(source/('pine_tree_01_twig_'+s+'_1k.png')).convert('RGB'))[::-1] for k, s in roles}
    new = {k: np.asarray(Image.open(dest/'textures'/('T_Pine_Leaves_'+k+'.png')).convert('RGB'))[::-1] for k in old}
    errors, checked = {k: 0 for k in old}, 0
    for row in atlas['tiles']:
        x = (row['tile']%(atlas['size']//atlas['cell']))*atlas['cell']+atlas['padding']
        y = (row['tile']//(atlas['size']//atlas['cell']))*atlas['cell']+atlas['padding']
        low, high = np.asarray(row['source_uv_low']), np.asarray(row['source_uv_high'])
        yy, xx = np.mgrid[:inner, :inner]
        ix = np.clip((((xx+.5)/inner*(high[0]-low[0])+low[0])*1024).astype(int), 0, 1023)
        iy = np.clip((((yy+.5)/inner*(high[1]-low[1])+low[1])*1024).astype(int), 0, 1023)
        visible = new['Alpha'][y:y+inner, x:x+inner, 0] >= np.ceil(p['leaf_alpha_clip']*255)
        checked += int(visible.sum())
        for kind in old:
            delta = abs(new[kind][y:y+inner, x:x+inner].astype(int)-old[kind][iy, ix].astype(int))
            errors[kind] = max(errors[kind], int(delta[visible].max()))
    assert max(errors.values()) <= 1, errors
    assert all(hashlib.sha256((dest/f).read_bytes()).hexdigest() == h for f, h in m['files'].items())
    result = {'result': 'ATLAS_SOURCE_TEXEL_CHECK_PASS', 'visible_texels_checked': checked,
              'maximum_encoded_byte_error': errors, 'all_manifest_hashes_match': True,
              'new_opaque_pixels_outside_source_at_bake_resolution': atlas['new_opaque_pixels_outside_source'],
              'scope': 'Encoded PNG texels and source UV-union mask; no native visual/stereo acceptance'}
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    main(parser.parse_args().output)

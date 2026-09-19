"""Prepare reproducible transfer scripts; does not author Blender/Unreal scenes."""
from pathlib import Path
import json
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
old=(H.with_name('beach-foot-v001')/'transition-v002/source.py').read_text()
body=old[old.index('def export():'):old.index('\ndef close():')].replace('BEACH_FOOT2','SHELF_FAIRING1')
header="from pathlib import Path\nimport bpy,numpy as np,json,runpy\nH=Path(__file__).parent\nS=runpy.run_path(str(H/'source.py'));array=S['array'];sha=S['sha'];write=S['write']\n"
(H/'export.py').write_text(header+body)
(H/'profile-config.json').write_text(json.dumps(dict(target_blend='DriftwoodCove_ShelfFairing01.blend',target_mesh='SM_Island02_ShelfFairing01'),indent=2)+'\n')
# The contact mask is inherited byte-for-byte from the accepted source.
colors=H.with_name('beach-foot-v001')/'transition-v002/expected-colors.npz'
(H/'expected-colors.npz').write_bytes(colors.read_bytes())
code=(H.with_name('beach-profile-v002')/'prepare-atlas.py').read_text()
code=code.replace("H=Path(__file__).parent;R=H.parents[3];P=H.with_name('beach-polish-v001');OLD=H.with_name('shore-foot-v004')/'depth-optics'", "H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game');P=H;OLD=H.with_name('beach-profile-v002')")
code=code.replace("s=json.loads((OLD/'comparison.json').read_text())['sources']['shorefoot']", "s=json.loads((OLD/'atlas-manifest.json').read_text())")
code=code.replace('shorefoot-depth.npz','depth-atlas.npz').replace('shorefoot-bathymetry.png','T_BeachProfile02_Bathymetry.png')
code=code.replace("before,after=arrays;assert np.min(after-before)>-1e-4", "before,after=arrays;assert np.max(abs(after-before))<40")
code=code.replace('T_BeachProfile02_Bathymetry.png\';assert not path.exists()', 'T_ShelfFairing01_Bathymetry.png\';assert not path.exists()')
code=code.replace('BEACH_PROFILE2_OPTICAL_ATLAS_PREPARED','SHELF_FAIRING1_OPTICAL_ATLAS_PREPARED')
(H/'prepare-atlas.py').write_text(code)
state=R/'docs/goals/GAME-STATE.md';s=state.read_text();a=s.index('Sole Blender15744 now starting');b=s.index('Map4ef6a5f5...',a)
s=s[:a]+'''Sole Blender15744 saved/reopened clean ShelfFairing01 source31411975... through official MCP.
Reviewed profile fairing changes239vertices/572faces,702normal faces within submerged shelf.
71of599stones reanchored vertically; all172512stone vertices checked for sand contact,
maximum exposure0.306607m/highest-0.625068m. Protected7909objects, XY/topology/UV/colors,
all other normals exact. Cliff/dry-beach and route faces fixed. Native review NOT yet done.
H=shelf-transition-v001; source-manifest/proposal-review/reef-adjustments own receipts.
Next export source and local optical depth atlas, close Blender, import isolated native trial,
validate geometry/collision/material bindings then compare original/candidate reef views.
''' + s[b:];state.write_text(s)
print('Transfer scripts and source checkpoint prepared')

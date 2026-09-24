"""Map already verified Blender exports to a diagnostic native LOD policy; no geometry edits."""
from pathlib import Path
import json,copy
H=Path(__file__).parent;P=H/'four-lod/pilot-A01';W=H/'direct-near/pilot-A01';W.mkdir(parents=True,exist_ok=False);(W/'export-1').mkdir()
old=json.loads((P/'export-1/manifest.json').read_text());rows=[]
for lod,source in enumerate((1,2,3,3)):
 row=copy.deepcopy(old['rows'][source]);row.update(lod=lod,original_source_lod=source);rows.append(row)
new=dict(result='EXISTING_VERIFIED_EXPORT_LOD_POLICY',blend_sha256=old['blend_sha256'],rows=rows,scope='Unmodified files exported by Blender; guarded individual-leaf model used at LOD0. No additional transition slot; three distant LODs retain original geometry/screens. This is a diagnostic policy, not a newly authored Blender export.')
(W/'export-1/manifest.json').write_text(json.dumps(new,indent=2)+'\n');(W/'authoring-config.json').write_text(json.dumps(dict(blend_name='../../four-lod/pilot-A01/DriftwoodCove_FoliageTransition03.blend'),indent=2)+'\n')
cfg=dict(folder='direct-near/pilot-A01',name='SM_Island02_LeafDirect01_Crown_A01',directory='/Game/SeaplaneVR/Islands/Island02/FoliageDirect_V1Trial',screens=[1,.3,.1,.025],build_source_lods=[0,1,2,3],preserve_bounds=True)
(H/'active-pilot.json').write_text(json.dumps(cfg,indent=2)+'\n')
s=(H/'import-pilot.py').read_text().replace('enumerate((0,0,1,2,3)[:count])',"enumerate(cfg.get('build_source_lods',(0,0,1,2,3)[:count]))")
s=s.replace("assert sub.set_lod_screen_sizes(mesh,screens);assert", "assert sub.set_lod_screen_sizes(mesh,screens);restore_bounds(N,original,mesh);assert")
s += '''
def restore_bounds(N,original,mesh):
 a=original.get_bounds();b=mesh.get_bounds();lo=[x-y for x,y in zip(N.xyz(a.origin),N.xyz(a.box_extent))];hi=[x+y for x,y in zip(N.xyz(a.origin),N.xyz(a.box_extent))];blo=[x-y for x,y in zip(N.xyz(b.origin),N.xyz(b.box_extent))];bhi=[x+y for x,y in zip(N.xyz(b.origin),N.xyz(b.box_extent))];positive=N.xyz(mesh.get_editor_property('positive_bounds_extension'));negative=N.xyz(mesh.get_editor_property('negative_bounds_extension'));dp=[max(0,x-y) for x,y in zip(hi,bhi)];dn=[max(0,x-y) for x,y in zip(blo,lo)];assert max(dp+dn)<5
 if max(dp+dn)>1e-7:
  mesh.set_editor_property('positive_bounds_extension',N.U.Vector(*[x+y for x,y in zip(positive,dp)]));mesh.set_editor_property('negative_bounds_extension',N.U.Vector(*[x+y for x,y in zip(negative,dn)]))
'''
(H/'import-pilot.py').write_text(s)
s=(H/'verify-native.py').read_text().replace("[1,.6,.3,.1,.025][:len(r['rows'])]", "([1,.3,.1,.025] if name.startswith('direct-near') else [1,.6,.3,.1,.025][:len(r['rows'])])").replace("(0,0,1,2,3)[:len(r['rows'])]", "((0,1,2,3) if name.startswith('direct-near') else (0,0,1,2,3)[:len(r['rows'])])")
(H/'verify-native.py').write_text(s)
print('Prepared direct near-model diagnostic using exact existing verified exports.')

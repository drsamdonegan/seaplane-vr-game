"""Derive the independent rooted trial from the already exercised placement helper."""
from pathlib import Path
H=Path(__file__).parent
s=(H/'native-pilot.py').read_text();assert "mode.startswith('ROOTED_')" not in s
s=s.replace('import json,gzip,copy,os,traceback,runpy','import json,gzip,copy,os,traceback,runpy,struct')
s=s.replace("KEY='_island02_canopy_fill1'","KEY='_island02_canopy_fill2'").replace("/L_CanopyFill01'","/L_CanopyFill02'").replace('.L_CanopyFill01:','.L_CanopyFill02:')
for a,b in [('source-manifest.json','root-source-manifest.json'),('trial-manifest.json','root-trial-manifest.json'),('world-trial.json.gz','world-root-trial.json.gz'),('native-inspection.json','root-native-inspection.json'),('native-placement-proof.json','root-native-placement-proof.json'),('visual-review.json','root-visual-review.json'),("'fresh-'","'root-fresh-'")]:s=s.replace(a,b)
old="assert all(v==0 for v in data[len(orig['custom']):]);"
new="expected=[struct.unpack('f',struct.pack('f',row[key]))[0] for row in source['placements'] if row['component']==g['component'] for key in ('root_width_delta','root_depth_local_cm')];assert data[len(orig['custom']):]==expected;"
assert old in s;s=s.replace(old,new)
old="ids=c.add_instances(transforms,True,True,False);assert list(ids)==list(range(start,start+len(rows)))"
new=old+"\n     assert c.get_editor_property('num_custom_data_floats')==2\n     for offset,row in enumerate(rows):\n      for j,key in enumerate(('root_width_delta','root_depth_local_cm')):assert c.set_custom_data_value(start+offset,j,row[key],offset==len(rows)-1 and j==1)"
assert old in s;s=s.replace(old,new)
old="verify();N.write(H/'root-native-inspection.json'"
new="""root_materials={};W=N.module('new_island_water_native');rootcode=(H.with_name('root-native-v001')/'root-offset.hlsl').read_text().strip();normalcode=(H.with_name('root-native-v001')/'root-normal.hlsl').read_text().strip()
   for row in source['placements']:
    c=U.find_object(None,row['component']);mat=c.get_material(0)
    if mat.get_path_name() in root_materials:continue
    sig,graph=W.graph_proof(N,mat);codes=[node.get('properties',{}).get('code','').strip() for node in graph['nodes']];assert rootcode in codes and normalcode in codes;limit=float(mat.get_editor_property('max_world_position_offset_displacement'));assert limit>=600
    root_materials[mat.get_path_name()]=dict(signature=sig,max_wpo_cm=limit,root_offset_and_normal_match_source=True)
   assert N.sha(H/'root-config.json')==source['root_config_sha256'];N.write(H/'root-native-material-proof.json',root_materials)
   verify();N.write(H/'root-native-inspection.json'"""
assert old in s;s=s.replace(old,new)
target=H/'native-rooted.py';assert not target.exists();target.write_text(s)
print(target)

from pathlib import Path
import json
H=Path(__file__).parent;P=H.with_name('home-root-natural-v001')
s=(P/'author.py').read_text().replace('HomeRootContact01','HomeRootContact02')
s=s.replace("S@np.asarray(item['position'])/100", "S@np.asarray(row.get('position_cm',item['position']))/100")
start=s.index(' requested=');end=s.index('\n for gi,i in sorted(requested):',start)
s=s[:start]+" requested={(0,223),(0,111),(19,1),(18,1),(12,0),(7,142),(5,89)}"+s[end:]
s=s.replace('Original native crowns, all LOD geometry and instance transforms are retained; runtime reads these per-instance width/depth controls.', 'Original native crown geometry, all LODs, yaw and scale are retained. Ninety-six unsupported roots move to nearby real terrain; runtime reads source-backed positions and root controls.')
s=s.replace("runtime_saved=False)", "runtime_saved=False,reanchored=len(P['h214']['reanchored']),maximum_translation_cm=max(r['translation_length_cm'] for r in P['h214']['reanchored']),material_bounds_cm=P['h214']['material_bounds_cm'])")
(H/'author.py').write_text(s)
(H/'close-blender.py').write_text((P/'close-blender.py').read_text().replace('HomeRootContacts01','HomeRootContacts02'))
v=json.loads((H/'views.json').read_text());f=json.loads((H/'fit-proposal.json').read_text());lookup={(r['group'],r['instance']):r for r in f['rows']}
for name,key,offset in [('root_ledge',(18,1),(400,650,180)),('root_ledge_neighbor',(12,0),(-300,700,180)),('root_outer',(7,142),(600,400,190)),('root_far_slope',(3,202),(500,700,180))]:
 p=lookup[key]['position_cm'];v[name]=dict(position_cm=[a+b for a,b in zip(p,offset)],target_cm=[p[0],p[1],p[2]+35])
v['root_ledge_wide']=dict(position_cm=[6400,-16200,5200],target_cm=[4600,-19700,4700])
(H/'views.json').write_text(json.dumps(v,indent=2))
print({k:f['h214'][k] for k in ['material_bounds_cm']});print('Relocated:',len(f['h214']['reanchored']))

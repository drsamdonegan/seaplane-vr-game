"""Prepare a bounded destination-masked palette study from the current delivered scene."""
from pathlib import Path
import json,subprocess,hashlib,math
H=Path(__file__).parent;P=H.with_name('beach-remesh-integration-v001');R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
baseline=read(P/'baseline.json');baseline.update(parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),saved=read(P/'production-manifest.json'),selectors=read(P/'launcher-selection.json')['selectors'],previous_turn='PROGRESS: AAA129 delivered the remeshed beach, matching optical atlas and current verified playable package.',hypothesis='Correct local shallow-water chroma with approximately constant linear luminance; preserve optical paths, depths, reflections, normals and all world geometry.')
for row in baseline['external_files']:assert sha(R/row['path'])==row['sha256']
for path,digest in baseline['unrelated'].items():assert sha(R/path)==digest
for row in baseline['selectors']:assert sha(Path(row['config']))==row['after_sha256']
write(H/'baseline.json',baseline)
views=read(P/'views.json');views['home']=read(H.with_name('horizon-water-v001')/'views.json')['home'];write(H/'views.json',views)
text=(P/'launch-owned.ps1').read_text(encoding='utf-8').replace('aaa129-beach-remesh-native-','aaa130-lagoon-palette-native-').replace('aaa126-beach-apron-native-1','aaa129-beach-remesh-native-2');(H/'launch-owned.ps1').write_text(text,encoding='utf-8')
text=(H.with_name('horizon-water-v001')/'prepare.py').read_text(encoding='utf-8').replace('HorizonWater_V1Trial','LagoonPalette_V1Trial').replace('HORIZON_VARIANT_SAVED','LAGOON_PALETTE_VARIANT_SAVED');(H/'prepare.py').write_text(text,encoding='utf-8')
graph=read(P/'water-candidate-graph.json');nodes={n['node']:n for n in graph['nodes']};pending=[v['node'] for v in graph['outputs'].values()];active=set()
while pending:
 n=pending.pop()
 if not n or n in active:continue
 active.add(n);pending.extend(nodes[n]['input_nodes_in_native_order'])
parameters={n['properties']['parameter_name']:n['node'] in active for n in nodes.values() if n['class']=='MaterialExpressionVectorParameter'}
assert parameters['ShallowColour'] is False
changes={
 'MaterialExpressionCustom_20': [('float3(0.018,0.255,0.21)','float3(0.01,0.25,0.27)'),('float3(0.004,0.225,0.215)','float3(0.003,0.218,0.282)'),('float3(.008,.145,.115)','float3(.004,.137,.196)')],
 'MaterialExpressionCustom_13': [('float3(0.012,0.19,0.18)','float3(0.007,0.183,0.26)')]}
variant={};rows=[]
for name,replacements in changes.items():
 node=next(n for n in graph['nodes'] if n['node'].endswith(':'+name));code=node['properties']['code'];assert node['node'] in active
 for old,new in replacements:
  assert code.count(old)==1;code=code.replace(old,new);rgb=lambda v:list(map(float,v.removeprefix('float3(').removesuffix(')').split(',')));luma=lambda v:sum(a*b for a,b in zip(rgb(v),(.2126,.7152,.0722)));rows.append(dict(node=name,before=old,after=new,before_linear_luminance=luma(old),after_linear_luminance=luma(new)))
 variant[name]=code
write(H/'variants.json',{'Turquoise01':variant});write(H/'palette-design.json',dict(source_signature=read(P/'water-manifest.json')['graph_signature'],active_vector_parameters=parameters,changed_literals=rows,scope='Only four RGB literals in two active colour/scattering nodes. Approximate luminance preservation is a design aid, not proof of rendered appearance. Existing spatial masks leave home branches unchanged.'))
text=(P/'verify-preservation.py').read_text(encoding='utf-8').replace("'aaa128-beach-remesh-checkpoint/head-verified.json'):","'aaa128-beach-remesh-checkpoint/head-verified.json','aaa129-beach-remesh-checkpoint/head-verified.json'):");(H/'verify-preservation.py').write_text(text,encoding='utf-8')
write(H/'references.json',dict(inspected=[dict(file=str(R/'docs/reference'/p),sha256=sha(R/'docs/reference'/p)) for p in ('new-island-2026-09-13/photo-3.jpg','new-island-compact-arch-2026-09-13/photo-6.jpg')],target='Cyan-turquoise shallows with visible sand/stone, richer blue depths and restrained reflected light; keep new grade and usable berth.'))
print(json.dumps(dict(parent=baseline['parent'],active_vector_parameters=parameters,changes=rows)))

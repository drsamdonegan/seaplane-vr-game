from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('jetty-surface-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(P/'baseline.json');b['saved']=read(P/'saved-manifest.json');b['previous_turn']='AAA53 Surface03 saved/reopened, unpackaged; AAA54 requested shorter broken boards'
rows=read(P/'protected-before.json')
for p,d in b['saved']['new_packages'].items():rows.append(dict(path='unreal/SeaplaneVR/Content/'+p,sha256=d,category='exact'))
for row in rows+b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for name,data in [('baseline.json',b),('protected-before.json',rows)]: (H/name).write_text(json.dumps(data,indent=2))
shutil.copy2(P/'world-candidate.json.gz',H/'world-baseline.json.gz')
shutil.copy2(P/'components.json',H/'previous-components.json')
cfg=read(R/'scripts/game/new_island_jetty.json');shutil.copy2(R/'scripts/game/new_island_jetty.json',H/'prior-config.json')
cfg.update(revision=2,stage='AAA54_SHORT_RICKETY_SOURCE',source_directory='artifacts/islands/island_02/jetty-shape-v002',native_directory='/Game/SeaplaneVR/Islands/Island02/JettyShape_V2Trial',anchor_island_local_m=[0,225,0])
cfg['deck'].update(length_m=13,edge_variation_m=.28,height_variation_m=.014)
cfg['barrels']['rows']=6;cfg['fenders']['rows']=4
cfg['shore_link'].update(length_m=5.5,hinge_relative_m=[0,12,1.02],float_contact_relative_m=[0,6.5,.45])
cfg['status_note']='NI-D10: half overall reach; jagged uneven planks. Original barrel scale and fixed world shore hinge retained.'
(H/'authoring-config.json').write_text(json.dumps(cfg,indent=2))
for suffix in ['source','native','fresh']:
 c=R/f'gates/mcp/aaa54-jetty-shape-{suffix}-1'
 old=R/('gates/mcp/aaa51-shoreline-form-source-1/launch.ps1' if suffix=='source' else 'gates/mcp/aaa53-jetty-surface-native-1/launch.ps1')
 t=old.read_text().replace('aaa51-shoreline-form-source-1',c.name).replace('aaa53-jetty-surface-native-1',c.name).replace('scratch/aaa53','scratch/aaa54')
 (c/'launch.ps1').write_text(t)
goal=R/'docs/goals/NEW-ISLAND-AAA-GOAL.md';t=goal.read_text();mark='## Accepted foundation and scope change'
note='**Latest user direction, NI-D10 (2026-09-20):** make the jetty about half as long, with much more haphazard, rickety and broken-looking wooden boards. This supersedes earlier instructions to preserve jetty dimensions. Retain full-size barrels, credible shore attachment, a usable walking path, floating motion and seaplane access.\n\n'
if 'NI-D10' not in t:goal.write_text(t.replace(mark,note+mark))
state=R/'docs/goals/GAME-STATE.md';t=state.read_text();a=t.index('**AAA53 in progress');z=t.index('**Delivered AAA52',a)
t=t[:a]+'''**AAA54 in progress / NI-D10 — half-length rickety jetty is the immediate priority.**
User requests much more haphazard, broken wooden boards and about half overall length.
Target37m→18.5m reach, fixed shore hinge; deck13m/link5.5m, anchor island-local[0,225,0].
Read jetty-shape-v002/AUTHORING.md. Native70point depth survey supports candidate:
north barrel bottom clearance~1.64m, outer berth~6.7m depth. Geometry not authored yet.
AAA53 JettySurface03 materials saved/reopened (21768/11912), both editors closed.
Map54019d6e686649ee21dcc9de39212116f2405d20b8ca3049289f04e0d4440a4c.
Fresh barrel view inspected. AAA53 is unpackaged; launcher remainsAAA52 below.
Keep these retained wood/barrel materials on the new shape. Preserve264protected/31external.
Source/native geometry, walking, shore attachment/motion and fresh/package verification next.
Do not package old-length material-only jetty in place of the user's requested shape change.
Camp cloth remains open; NI-AAA ACTIVE.

'''+t[z:];state.write_text(t)
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('''# Resume NI-AAA
Read CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and the top NEW-ISLAND block in GAME-STATE.md.
Current priority NI-D10: jetty half as long; haphazard rickety broken-looking boards.
AAA54 source directory: artifacts/islands/island_02/jetty-shape-v002; read AUTHORING.md.
AAA53 materials saved/reopened, map54019d6e686649ee21dcc9de39212116f2405d20b8ca3049289f04e0d4440a4c; not packaged.
Both launchers remain verified AAA52 canopy-surface-1. Preserve unrelated combat work.
Use official Blender MCP / serial Unreal MCP, one GPU owner, fresh inventory before launch.
Do not repeat earlier accepted cliff work or claim full AAA acceptance.
''')
(H/'AUTHORING.md').write_text('''# AAA54 / NI-D10
User explicitly requests half the jetty length and much more haphazard, rickety, broken boards.
Prior overall37m→18.5m target. Deck13m/link5.5m; same2.4m width and real barrel sizes.
Shore hinge world-local[0,237,1.02] fixed; anchor moves[0,213,0]→[0,225,0].
70 native read-only rays: see jetty-surface-v001/short-jetty-depth-survey.json.
Retain Surface03 barrel / Surface01 wood materials, corrected curved normals.
Author versioned source via official Blender MCP; jagged ends, edge splits and uneven boards;
keep a continuous usable centre walking corridor. Verify imported triangles/UV/normals,
static contacts, support and dynamic shore endpoint/collision synchronization.
Protected264files/31external baseline. AAA53 saved/reopened, unpackaged. Launcher AAA52.
No geometry authoring yet. Full NI-AAA remains active, camp cloth still open.
''')
print('AAA54 pinned and user direction persisted')

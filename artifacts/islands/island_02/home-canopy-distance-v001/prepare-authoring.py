from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
groups=read(H/'groups.json');graphs=read(H/'materials.json');textures=read(H/'texture-sources.json');mats={}
for path,row in graphs.items():
    nodes=row['graph']['nodes'];tex=[n['properties']['texture'] for n in nodes if 'texture' in n['properties']]
    leaf='Leaves' in path;bough='Occlusion' in path
    color=next(t for t in tex if ('T_LeafMask02' in t if bough else 'Base' in t))
    mask=next((t for t in tex if 'T_LeafMask01' in t),None)
    tint=next((n['properties']['constant'] for n in nodes if n['class']=='MaterialExpressionConstant3Vector'),[1,1,1,1]) if leaf else [1,1,1,1]
    mats[path]=dict(color=textures[color]['sources'][0],mask=textures[mask]['sources'][0] if mask else None,use_color_alpha=bough,tint=tint,leaf=leaf)
source_paths={p for m in mats.values() for p in [m['color'],m['mask']] if p}
assert all(Path(p).is_file() for p in source_paths)
config=dict(intent='Far-only six-view crown cards baked from the actual authored tree shapes and existing leaf textures; preserve original near and middle meshes.',
    owner=19768,atlas_tile=512,atlas_columns=4,atlas_rows=2,alpha_threshold=.35,screen_transition=.008,end_cull_cm=800000,
    views=[dict(yaw_deg=x,tilt_deg=0) for x in [0,45,90,135]]+[dict(yaw_deg=0,tilt_deg=90),dict(yaw_deg=0,tilt_deg=45)],
    materials=mats,groups=groups,geometry=read(H/'geometry-manifest.json'),section_slots=read(H/'section-slots.json'),
    texture_hashes={p:sha(Path(p)) for p in sorted(source_paths)})
(H/'authoring-config.json').write_text(json.dumps(config,indent=2))
(H/'inspect-blender-request.json').write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code="import bpy,os\nassert os.getpid()==19768\nresult={'pid':os.getpid(),'path':bpy.data.filepath,'dirty':bpy.data.is_dirty,'objects':[o.name for o in bpy.data.objects]}"))))
p=R/'docs/goals/GAME-STATE.md';state=p.read_text(encoding='utf-8')
note='''**AAA204 LIVE — distant home woodland.**
Previous turn PROGRESS:cc43a49e24796bd3caf78b54f9da5699c1495437.
H204=artifacts/islands/island_02/home-canopy-distance-v001 (D-backed).
Fresh Unreal19028 inspected exact677actor H203 world and all18home tree groups:
3770trees, end cull220000cm, LOD triangles258427/8116/8116/8116 and screens1/.3/0/0.
Three native before views captured; home_aerial and home_glade actually viewed.
Actual LOD1 geometry, material graphs, texture sources and section slots exported.
Versioned far-only six-view canopy cards will use these authored crowns and leaf
textures, preserving original near/middle meshes and the compact island's assets.
Unreal19028 closed exit0, waiter82712 complete. Blender19768 ACTIVE on MCP9876.
Native helper still bound to closed19028; rebind only after fresh editor ownership.
Temporary dispatcher installed; exact original is H204/dispatcher.before.py.
Current delivered map/package and both launchers remain H203 home-lagoon-beauty-4.
NEXT: inspect Blender, author and visually review one crown atlas/proxy, then
native far/mid/near comparison before wider integration. No flight tests.
Full NI-AAA remains active/incomplete; no visual or performance approval claimed.

'''
marker='**AAA203 DELIVERED';assert '**AAA204 LIVE' not in state
p.write_text(state.replace(marker,note+marker,1),encoding='utf-8');(H/'checkpoint.txt').write_text(note.rstrip()+'\n')
print('Crown authoring inputs and live checkpoint prepared.')

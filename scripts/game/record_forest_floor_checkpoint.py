"""Record the saved material checkpoint without rewriting historical runtime evidence."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[2]
SHARED=ROOT.parent/'Seaplanes/docs/goals'

def insert_after_title(path,text):
    data=path.read_bytes();marker=b'\n';idx=data.index(marker)+1
    assert text.encode('utf-8') not in data
    path.write_bytes(data[:idx]+b'\n'+text.encode('utf-8')+b'\n\n'+data[idx:])

profile=ROOT/'scripts/game/forest_floor.json';p=json.loads(profile.read_text());assert p['stage']=='SAVED'
for key in ['repair_prepared_textures','repair_contact_only']:p.pop(key,None)
p['fresh_receipt']='gates/mcp/floor-fresh-1/result.json'
p['cost_receipts']=['gates/mcp/floor-cost-grove-1/result.json','gates/mcp/floor-cost-plateau-1/result.json']
profile.write_text(json.dumps(p,indent=2)+'\n',encoding='utf-8')
message='''**Forest floor and root contacts saved — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-forest-floor/README.md). Blender MCP identifies the grove's untreated RearRidge surface, previews a 2.3m scanned leaf-litter tile, and blends the existing crown's pale ground skirt below local12cm. Unreal MCP prepares six assets and changes only four terrain material slots plus the existing64-crown trunk slot. Source2/3, native2/3; first native preview is too pale because the16-bit sRGB PNG is imported as RGBA16 linear. Explicit8-bit sRGB conversion preserves decoded source colour within max0.002517/mean0.000328; second native preview improves detail and root contacts across eight held views. Two preparation API failures are retained and corrected before scene mutation. Twelve240-frame material A/B captures give added close-grove GPU medians0.1725/0.2959/0.14085ms; plateau +0.26525/-0.08090/+0.07830ms. Whole candidate17.344–17.488ms grove,8.182–8.465ms plateau, RTX3070/D3D11SM5/mono; no native90/stereo claim. Saved map a60cdfbe50a5a20456764d0e1a635f068260d0aac8f80992ee48c90faecd7d4a,336actors/1271packages; all1264previous non-map bytes, geometry/collision/routes, tree poses/LODs/foliage shading and six unrelated edits remain intact. Fresh25876 verifies the saved world, materials, texture settings and all bytes clean. Original terrain/crown sources unchanged. Coarse forest, limestone joins, undergrowth, lighting/water motion, aircraft/cockpit and AAA/current combined package/fullPSVR2journey remain open. Next independent environment item: varied low understory and natural ground transitions in the shore-to-pier/rim views, using a reviewed licensed small shrub/ground plant source before native placement; preserve routes and measure added cost. Prior canopy and cliff caps remain closed; no unchanged floor retune, fourth canopy render, broad crown rollout or repeated passing audit.'''
insert_after_title(SHARED/'GAME-PLAN.md',message)
insert_after_title(SHARED/'GAME-RUNBOOK.md',message)
state=SHARED/'GAME-STATE.md';b=state.read_bytes();start=b.index(b'ACTIVE:');end=b.index(b'\n',start)
active=b'ACTIVE: root01a06e5e saved forest floor/root contacts, fresh25876 passed. Final fresh captures/normal close, archive and scoped commit in progress. Next independent low understory/ground transitions. Source2/3/native2/3; all prior canopy/cliff caps preserved. No approval pending.'
b=b[:start]+active+b[end:];state.write_bytes(b);insert_after_title(state,message)
overview=ROOT/'docs/audits/2026-09-07-environment-status.md';b=overview.read_bytes();start=b.index(b'Latest:');end=b.index(b'\n',start)
latest='Latest: [forest floor and root contacts](2026-09-08-forest-floor/README.md) save physical-scale leaf litter on four terrain meshes and blend the existing64-crown root skirts. Source2/3/native2/3; fresh persistence passes for336actors/1271packages. Close-grove added material cost is0.14–0.30ms in monoscopic editor measurements. Three fresh views are reviewed separately. Coarse canopy/cliffs and full AAA/stereo/native90 acceptance remain open. The earlier distant canopy trial remains rejected at3/3; its caps are unchanged.'
overview.write_bytes(b[:start]+latest.encode('utf-8')+b[end:])
runtime=ROOT/'docs/PSVR2_UNREAL_IMPLEMENTATION_PLAN.md';b=runtime.read_bytes();start=b.index(b'Current environment state');end=b.index(b'\n\n',start) if b'\n\n' in b[start:] else -1
# This document uses CRLF, so find the first paragraph terminator in its native bytes.
crlf=b.find(b'\r\n\r\n',start);lf=b.find(b'\n\n',start);end=min(x for x in [crlf,lf] if x>=0)
text='Current environment state (2026-09-08): [forest floor/root-contact audit](audits/2026-09-08-forest-floor/README.md) saves six new material/texture assets and five material bindings, with336actors/1271packages and fresh persistence verified. Physical-scale leaf litter replaces the stretched ridge finish and blends the saved64-crown ground skirts. Geometry, collision, tree placement/LOD policy, lighting, physics, water provider, XR, input, flight, cockpit and boarding contracts below are unchanged. Two-camera monoscopic material cost is measured; this does not pass stereo/native90 or AAA. The [environment overview](audits/2026-09-07-environment-status.md) and shared GAME-STATE/RUNBOOK own current visual gaps, next work and closed trial caps. Current combined packaging and complete actualPSVR2/Sense journey remain open.'
runtime.write_bytes(b[:start]+text.encode('utf-8')+b[end:])
print('Updated product/runbook/live state, environment overview and runtime checkpoint.')

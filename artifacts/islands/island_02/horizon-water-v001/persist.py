"""Update the durable goal handoff after verified playable delivery."""
from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'launcher-selection.json')['result']=='CURRENT_INTEGRATED_BUILD_SELECTED'
assert read(H/'preservation.json')['selected_new_package']
assert read(H/'runtime-retention.json')['result']=='RETAIN_HORIZON_WATER_DELIVERY'
note="""**AAA115 — distant water speckles fixed and delivered; NI-AAA ACTIVE / PROGRESS.**
H115=artifacts/islands/island_02/horizon-water-v001. NI-V114-HORIZON-01 was a dark
horizontal dotted band on distant water. Reversible native isolation retained it
with deep ocean/terrain hidden, refraction disabled and shore-gradient normals
removed. Flat final normals removed it. The accepted HorizonFiltered01 fades final
normal detail at pixel world footprints150..600cm; nearby ripples/reflections remain.
This is rendering attribution, not proof of an exact GPU arithmetic failure.
Only Custom17 changed; all other graph nodes, outputs, settings and explicit texture
bindings are exact. Physical waves, displacement and gameplay remain unchanged.

Four matched native view pairs inspected, with warmed home-2 replacing soft home-1.
Both moving camera runs have47 actual frames;000/023/046 inspected in each. The
candidate clears the distant dots through those sampled views. Four600-frame native
ABAB phases measured mean GPU medians11.51965ms original /11.45235ms filtered,
comparable mono-editor cost rather than a speedup or headset budget acceptance.
Six material packages saved with no compiler errors; fresh17440 verified all graphs,
TextureObject/TextureSample bindings and bytes. Two diagnostics remain unassigned.

Only GEN_Sea slot0/override0 changed across625 actors. Map a3ed9b08 saved/reloaded;
BuiltData148e438f exact. Rollback is byte-exact previous map56085884. Both editors
10544/17440 closed. BuildCookRun horizon-water-1 succeeded. Initial finish check
caught the explicit Windows archive-root layout; files were moved intact into its
Windows child and unchanged integrity checks rerun. No verifier threshold weakened.
Both public launchers now select:
D:/SeaplaneVR-Builds/new-island-horizon-water-1/archive/Windows/Windows
Previous entrance-light-1 archive remains intact. Current package/source/cook/archive
hashes, required dependencies and four packaged views passed. Native camera poses
and600 CSV frames/view verified at1600x900 D3D11/SM5. Startup retains one possessed
explorer, independent aircraft, initial gangway state and the airborne rival. These
are diagnostic stationary views, not played flight/taxi/escape or stereo evidence.

Flowing cliff caustics, accepted cliffs, canopy, beach,15coastal rocks and18.5m jetty
are preserved. Protected authored pins,31 external files,19 unrelated files and prior
AAA85..114 checkpoint files remain exact outside declared map/shared-document edits.
Original route and home environment remain intact. Saved current material is4409
pixel/190vertex instructions and16 samplers. The bounded horizon fix is delivered;
full AAA01..08 and user/headset acceptance remain open.

NEXT: present the existing actual cliff-caustics motion preview and updated playable
build for user visual review. Continue the largest remaining evidenced issue, with
NI-V56-BED-01 (submerged arch support edge) still open. AAA112 detached rock cover
and AAA113 small recessed relief are rejected; do not repeat them or add tiny tint/
scatter trials. Before any further bed change, inspect a materially different broad
seabed-to-wall transition in the source against the accepted dry cliffs and protected
central route, using matched downward/taxi views. Normal played arrival/taxi/escape,
stereo90Hz and final user visual review remain separate outstanding requirements.
Do not repeat successful warm/static/package checks on unchanged content.

"""
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');a=s.index('**AAA115');b=s.index('**AAA114',a);p.write_text(s[:a]+note+s[b:],encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+note.rstrip()+'\n',encoding='utf-8')
p=H/'production-manifest.json';v=read(p);v['package_pending']=False;p.write_text(json.dumps(v,indent=2)+'\n')
print('AAA115 delivered checkpoint handoff saved; broader goal remains active')

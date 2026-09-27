from pathlib import Path
import hashlib,json
H=Path(__file__).parent;E=Path('C:/Program Files/Epic Games/UE_5.8/Engine/Source/Runtime')
specs=[('Windows/D3D11RHI/Private/D3D11Commands.cpp',[1095,1118,1133,1173],'Direct draws call RHI_DRAW_CALL_STATS; indirect draws call RHI_DRAW_CALL_INC only.'),('RHI/Public/RHIStats.h',[137,145],'STATS counts primitives and vertices; INC increments NumDraws only.'),('Core/Private/Misc/OutputDeviceHelper.cpp',[24,30,35,39],'Log prefix uses game-thread GFrameCounter modulo1000; it is not the captured render-thread frame ID.'),('Engine/Private/HierarchicalInstancedStaticMesh.cpp',[1039,1043,1047,1313,1317,1416,1420],'LogFoliageFrame selects render-thread frame+2; HISM batches report LOD, section, aggregate instances/triangles and shadow-frustum state before final GPU culling.'),('Renderer/Private/InstanceCulling/InstanceCullingContext.cpp',[1770,1787,1795],'Instance culling can submit indirect draw arguments and material/resource debug events.'),('RHI/Private/GPUProfiler.cpp',[112,2198],'ProfileGPU logs captured frame work; ShowUI can be disabled.')]
rows=[]
for relative,lines,finding in specs:
    p=E/relative;rows.append(dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),lines=lines,finding=finding))
result=dict(engine='Unreal5.8.2 installed source',sources=rows,correction='Equal D3D11 RHI/PrimitivesDrawn values do not prove equal HISM geometry work. Near LOD0 batches do appear on the inner approach. H188 total GPU timing still shows no measured pilot gain at its camera; its unchanged primitive counter must not justify an absent-near-LOD claim.',scope='Source-grounded diagnostic semantics; final rasterized instance counts are not read back here.')
(H/'engine-findings.json').write_text(json.dumps(result,indent=2)+'\n')
invalid=[]
for p in sorted(H.glob('aaa189-profile-*.log')):
    raw=p.read_text();assert 'GPU Profile for Frame' in raw
    if 'RenderGraphExecute - Scene' not in raw and 'BasePass' not in raw and 'Basepass' not in raw:
        invalid.append(dict(path=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),reason='Captured Slate/editor UI frame without scene passes; exclude from environment cost conclusions.'))
(H/'excluded-editor-profiles.json').write_text(json.dumps(dict(result='EDITOR_UI_ONLY_PROFILES_EXCLUDED',profiles=invalid),indent=2)+'\n')
print('Pinned engine semantics; excluded editor profiles',len(invalid))

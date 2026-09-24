from pathlib import Path
import json,re
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-coast-fracture';rows=[]
for gate in ('aaa71-coast-fracture-native-1','aaa71-coast-fracture-native-2'):
 p=R/'gates/mcp'/gate/'editor.log';lines=p.read_text(encoding='utf-8',errors='replace').splitlines();failed=[dict(line=i+1,text=line) for i,line in enumerate(lines) if 'Failed to compile Material' in line];assert all('/Engine/BufferVisualization/CustomDepthWorldUnits.' in x['text'] for x in failed)
 rows.append(dict(gate=gate,material_compile_failures=failed,session_errors=[dict(line=i+1,text=line) for i,line in enumerate(lines) if 'Unknown session id' in line],fatal_lines=[dict(line=i+1,text=line) for i,line in enumerate(lines) if 'Fatal:' in line]))
(H/'log-review.json').write_text(json.dumps(dict(result='LOG_REVIEW_WITH_EXISTING_ENGINE_DEBUG_SHADER_FAILURE',rows=rows,scope='No new shader authored. Existing D3D11 CustomDepthWorldUnits debug material fails during screenshots; not a clean all-engine shader pass. MCP stale sessions recovered on fresh discovery.'),indent=2)+'\n',encoding='utf-8')
note='Unreal logs retain the existing D3D11 CustomDepthWorldUnits debug-material compile\nerror during screenshots. No new shader was authored. Fresh MCP session discovery\nrecovered stale-session messages; logs and failure locations are retained.\n'
for p in (H/'AUTHORING.md',A/'README.md'):
 s=p.read_text(encoding='utf-8');assert note not in s;p.write_text(s+'\n'+note,encoding='utf-8')
for p in (R/'docs/goals/GAME-STATE.md',R/'docs/goals/NEW-ISLAND-PROMPT.md'):
 s=p.read_text(encoding='utf-8');start=s.index('**AAA71 —');where=s.index('No VR90, whole-scene or gameplay performance acceptance.\n',start)+len('No VR90, whole-scene or gameplay performance acceptance.\n');s=s[:where]+note+s[where:];p.write_text(s,encoding='utf-8')
p=H.with_name('coast-transition-v001')/'checkpoint.py';s=p.read_text(encoding='utf-8').replace('2026-09-21-coast-transition','2026-09-21-coast-fracture').replace('COAST_TRANSITION_PRESERVATION_PASS','COAST_FRACTURE_PRESERVATION_PASS').replace('assets-verified-14064.json','assets-verified-23872.json').replace('Author shallower coastal rock shelf and retain clear-water art trials','Sculpt fractured coastal rock shelf and retain native visual and cost evidence').replace('aaa70-coast-transition-checkpoint','aaa71-coast-fracture-checkpoint');(H/'checkpoint.py').write_text(s,encoding='utf-8')
print(json.dumps(dict(compile_failure_counts=[len(r['material_compile_failures']) for r in rows],fatal_counts=[len(r['fatal_lines']) for r in rows])))

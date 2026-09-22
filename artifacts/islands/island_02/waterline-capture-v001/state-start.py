from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3];pid=json.loads((R/'gates/journey-package/runtime-waterline-capture-146-1/launch.json').read_text(encoding='utf-8-sig'))['pid']
block=f'''**AAA146 - waterline capture-start diagnosis IN PROGRESS; NI-AAA ACTIVE.**
H146=artifacts/islands/island_02/waterline-capture-v001; parent636f35b3.
Previous turn PROGRESS: AAA145 delivered reviewed shoreline and new playable build.
All7AAA145frame maxima are CSVrow0, with~80k extra processed timestamps. Engine
CsvProfiler.cpp confirms development capture benchmark defaulton and synchronous
processing undercsvNoProcessingThread. This identifies startup contamination, not
yet the complete cause of144ms. Current package/source/map/selectors remain exact.
Owned runtime PID{pid}, execsession44230, runtime-waterline-capture-146-1:
fixed waterline camera, benchmarkon600/off3600/on600frames, no capture-time shots.
Next analyze actual4800camera/timing rows and preserve all raw maxima, then close
owner and record conclusions. No art/asset/package/launcher changes intended.
Whole AAA, user visual approval, played journey and stereo remain open.

'''
p=R/'docs/goals/GAME-STATE.md';t=p.read_text(encoding='utf-8');a=t.index('**AAA145');p.write_bytes((t[:a]+block+t[a:]).encode());(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_bytes(('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block.rstrip()+'\n').encode())

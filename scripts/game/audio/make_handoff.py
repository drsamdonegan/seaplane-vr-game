"""Record only the audio files needed by the separate controls/playtest checkout."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[3]
paths=[]
for folder in ('unreal/SeaplaneVR/Source/SeaplaneVR/Public/Audio',
               'unreal/SeaplaneVR/Source/SeaplaneVR/Private/Audio',
               'unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Audio',
               'unreal/SeaplaneVR/Content/SeaplaneVR/Audio/Island_V1'):
    paths.extend(p for p in (ROOT/folder).iterdir() if p.is_file())
paths.append(ROOT/'artifacts/audio/island-v1/config-overlay.ini')
rows=[{'path':str(p.relative_to(ROOT)).replace('\\','/'),'bytes':p.stat().st_size,
       'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(paths)]
result={'scope':'Island audio only; no saved map/player/flight edits',
        'config':'Merge config-overlay.ini sections into existing DefaultGame.ini; preserve dot-prefixed ShoreSegments entries and ClearArray. Do not copy all main config.',
        'audio_test':'SeaplaneVR.Audio.Island',
        'files':rows}
(ROOT/'artifacts/audio/island-v1/handoff.json').write_text(json.dumps(result,indent=2)+'\n')
print(len(rows),'ready files',sum(r['bytes'] for r in rows),'bytes')

from pathlib import Path
import json, hashlib
p=Path('scripts/game/client_campaign_evidence.json')
data=json.loads(p.read_text())
choices={
 'SeaplaneVR.Journey.ClientUnmoor':('gates/journey-client/journey-unmoor-p3-20260906/cycle-2/manifest.json','gates/p3-unmoor/build-provenance-2.json'),
 'SeaplaneVR.Journey.ClientGangway':('gates/journey-client/journey-gangway-p3-20260906/cycle-1/manifest.json','docs/audits/2026-09-06-gangway-pose/raw/gates/p3-gangway-pose/build-3-provenance.json'),
}
for row in data['campaigns']:
    if row['name'] in choices:
        path,proof=choices[row['name']]
        assert Path(path).is_file() and Path(proof).is_file()
        row['receipt']={'path':path,'sha256':hashlib.sha256(Path(path).read_bytes()).hexdigest(),'retained_build_provenance':proof}
p.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8',newline='')

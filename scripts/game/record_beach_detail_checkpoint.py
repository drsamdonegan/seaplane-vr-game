"""Record the saved beach checkpoint and the user's beach/cliff priority."""
from pathlib import Path
import json,re
ROOT=Path(__file__).resolve().parents[2]
AUDIT=ROOT/'docs/audits/2026-09-08-beach-detail'

def main():
    index=json.loads((AUDIT/'index.json').read_text())
    assert index['result']=='SAVED_BEACH_DETAIL_FRESH_VERIFIED'
    log=(ROOT/'gates/beach-detail/editor-3/editor.log').read_text(encoding='utf-8-sig')
    assert 'LogExit: Exiting.' in log
    close=re.findall(r'Log file closed, ([^\r\n]+)',log)[-1]
    direction=('**Current visual priority — 2026-09-08:** The user expects little time among the trees. '
               'Keep the grove reasonable as background and direct art work to AAA beach and lagoon cliffs, judged from walking, pier and aircraft views. '
               'Further forest planting and close-grove/fade work are deferred; performance and the full Unreal/PSVR2 goal remain open.')
    status=('**Beach gravel transitions saved — 2026-09-08:** [audit](LINK). '
            'Blender MCP reviews a measured 3 m coastal gravel source; Unreal MCP blends it around fifteen existing shore rocks. '
            'One beach material binding and five new assets are saved, source/native cycle 1/3. '
            'Five matched views improve close ground detail; three fresh views confirm persistence. '
            'Fresh editor 44988 verifies 344 actors, 1,295 package hashes, clean assets and all foliage policies. '
            'All 1,289 previous non-map packages and six unrelated edits remain unchanged. '
            'Added base-pass cost is 0.159–0.161 ms with no extra draw calls; this is a desktop measurement, not headset acceptance. '
            'The wider beach, cliff repetition/joins, water and aircraft still need substantial work. '
            'Next: inspect the main cliff material projection and source scale; both rock colour channels currently use the same generated limestone image, and both normal channels use the same normal. '
            'Use that evidence to define a backing-material correction, preserving routes and existing geometry while retaining all parked cladding/scan/heightfield caps. '
            'Do not repeat the completed beach comparisons or return to forest detailing.')
    targets={ROOT.parent/'Seaplanes/docs/goals'/name:'../../../seaplane-vr-game/docs/audits/2026-09-08-beach-detail/README.md' for name in ['GAME-PLAN.md','GAME-RUNBOOK.md','GAME-STATE.md']}
    targets.update({ROOT/'docs/PSVR2_UNREAL_IMPLEMENTATION_PLAN.md':'audits/2026-09-08-beach-detail/README.md',ROOT/'docs/audits/2026-09-07-environment-status.md':'2026-09-08-beach-detail/README.md'})
    for path,link in targets.items():
        data=path.read_bytes();assert b'Beach gravel transitions saved' not in data
        first=data.index(b'\n')+1;note=('\r\n'+direction+'\r\n\r\n'+status.replace('LINK',link)+'\r\n\r\n').encode()
        data=data[:first]+note+data[first:]
        if path.name=='GAME-STATE.md':
            active=('ACTIVE: root01a06e5e completed beach gravel source/native cycle 1/3, saved and fresh-verified. All owned engines closed. '
                    'Next: main lagoon cliff material projection/source-scale correction from beach and pier views. Current grove is background; forest detailing deferred. '
                    'Prior cladding/scan/heightfield caps remain closed. No approval pending.')
            data,count=re.subn(rb'^ACTIVE: [^\r\n]*',active.encode(),data,count=1,flags=re.M);assert count==1
        path.write_bytes(data)
    path=AUDIT/'README.md';data=path.read_text()
    anchor='Fresh-editor verification and the evidence archive are recorded when complete.';assert data.count(anchor)==1
    replacement=(f'Fresh editor 44988 verifies 344 actors and all 1,295 native package hashes, with no dirty assets. '
                 f'All foliage poses and recorded distance policies are preserved. The three fresh shore/beach/pier images confirm saved appearance. '
                 f'Only the previous map changes; all 1,289 previous non-map packages and six unrelated working-tree edits remain intact.\n\n'
                 f'Map SHA256: `{index["map_sha256"]}`.\n\n'
                 f'The three owned Unreal editors exit normally; the final log closes at {close} Sydney. '
                 f'Blender 42352 was stopped after its saved source reopened clean. No engine is left open. '
                 f'The archive contains {index["payloads"]:,} hash-verified payloads totaling {index["bytes"]:,} bytes.\n\n'
                 '![Previous rock-to-sand contact](before-shore.png)\n\n'
                 '![Saved gravel transitions in Unreal](saved-shore.png)\n\n'
                 '![Current broader beach and cliffs — still below target](saved-beach.png)')
    path.write_text(data.replace(anchor,replacement).rstrip()+'\n')
    print('Updated three shared authorities, runtime/status documents and beach audit.')

if __name__=='__main__':main()

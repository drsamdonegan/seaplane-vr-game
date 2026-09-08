"""Record the completed, archived native plant checkpoint without changing older evidence."""
from pathlib import Path
import json, re

ROOT = Path(__file__).resolve().parents[2]
SHARED = ROOT.parent / 'Seaplanes/docs/goals'
AUDIT = ROOT / 'docs/audits/2026-09-08-understory'


def main():
    index = json.loads((AUDIT / 'index.json').read_text())
    assert index['result'] == 'SAVED_UNDERSTORY_FRESH_VERIFIED'
    log = (ROOT / 'gates/understory-native/editor-2/editor.log').read_text(encoding='utf-8-sig')
    assert 'LogExit: Exiting.' in log
    close = re.findall(r'Log file closed, ([^\r\n]+)', log)[-1]
    next_step = ('Next: improve the rock-to-sand ground transitions around the three shrub patches with a bounded native material/contact study. '
                 'Inspect current surface bindings and root/contact views first; preserve existing plants, terrain, collision and walking/boarding routes. '
                 'Then review moving plant readability and fade before wider planting. Keep understory source/native cycles at 1/3, floor cycles at 2/3 and all prior canopy/cliff caps; do not repeat passing import, timing or fresh checks unchanged.')
    text = (f'**Low shrubs and ferns saved — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-understory/README.md). '
            f'Blender MCP prepares four shrub and four fern variants; Unreal MCP saves 24 shrubs and 56 ferns in eight groups across five patches. '
            f'Source cycle 1/3, native cycle 1/3. Six matched views show improved close vegetation; two obstructed distant grove views are excluded. '
            f'All 16 native mesh levels pass position/topology/UV/normal correspondence, both materials compile, and fresh editor 41964 verifies 344 actors and 1,290 packages clean. '
            f'All 1,270 previous non-map packages, routes, tree/grass policies and six unrelated edits remain intact. Map SHA256: `{index["map_sha256"]}`. '
            f'Twelve 240-frame visibility controls measure added grove GPU cost of 0.015/0.144/0.204 ms; shore +0.008/+0.226/-0.112 ms. '
            f'Whole-scene GPU time is 18.803–18.863 ms in the grove and 8.326–8.610 ms at the shore on RTX 3070/D3D11 SM5/mono; native 90 Hz and stereo remain open. '
            f'Original sources remain intact; both editors exit normally, last {close} Sydney. '
            f'{index["payloads"]:,} payloads totaling {index["bytes"]:,} bytes are archived and hash-verified. '
            f'Whole environment remains below AAA: broader forest, limestone, ground transitions, water motion and aircraft/cockpit still need work. '
            f'Current combined package and full PSVR2 journey remain open. {next_step}')
    for name in ['GAME-PLAN.md', 'GAME-RUNBOOK.md', 'GAME-STATE.md']:
        path = SHARED / name
        data = path.read_bytes()
        assert b'Low shrubs and ferns saved' not in data
        first = data.index(b'\n') + 1
        data = data[:first] + ('\r\n' + text + '\r\n\r\n').encode() + data[first:]
        if name == 'GAME-STATE.md':
            active = ('ACTIVE: root01a06e5e completed the 80-plant understory checkpoint, source cycle 1/3 and native cycle 1/3 saved and fresh-verified. '
                      'All owned engines closed. Next: rock-to-sand contact transitions, then moving plant/fade review before broader planting. '
                      'Prior canopy/cliff caps stay closed. No approval pending.')
            data, count = re.subn(rb'^ACTIVE: [^\r\n]*', active.encode(), data, count=1, flags=re.M)
            assert count == 1
        path.write_bytes(data)
    for file in ['docs/PSVR2_UNREAL_IMPLEMENTATION_PLAN.md', 'docs/audits/2026-09-07-environment-status.md']:
        path = ROOT / file
        data = path.read_bytes()
        assert b'Low shrubs and ferns saved' not in data
        note = text.replace('../../../seaplane-vr-game/docs/audits/2026-09-08-understory/README.md',
                            'audits/2026-09-08-understory/README.md' if file.endswith('IMPLEMENTATION_PLAN.md') else '2026-09-08-understory/README.md')
        first = data.index(b'\n') + 1
        path.write_bytes(data[:first] + ('\n' + note + '\n\n').encode() + data[first:])
    path = AUDIT / 'README.md'
    data = path.read_text()
    anchor = 'Final timing, saved map and fresh-editor evidence are recorded below when complete.'
    assert data.count(anchor) == 1
    replacement = f'''| View | Added GPU median, three pairs | Whole candidate GPU median |
|---|---|---|
| Shore close | +0.0082 / +0.2264 / −0.1117 ms | 8.326–8.610 ms |
| Grove close | +0.0154 / +0.1439 / +0.2043 ms | 18.803–18.863 ms |

Shore timing varies with the existing shadow pass; the small negative pair is not an
optimization claim. Base-pass differences are +0.042–0.045 ms at the shore and
+0.035–0.215 ms at the grove. Draw-call medians add 40 and 16 respectively. The grove's
total cost still exceeds a native 90 Hz budget; broad planting remains pending.

Fresh editor 41964 verifies the saved 344-actor world, all 80 plant poses, eight bounds,
texture/mesh settings, previous forest policies and 1,290 package hashes with no dirty
assets. Three fresh images confirm shore/grove/aerial appearance. All 1,270 pre-existing
non-map packages and six unrelated working-tree edits remain unchanged.

Map SHA256: `{index['map_sha256']}`.
Both owned editors exit normally; the final log closes at {close} Sydney.
Blender 39516 is explicitly stopped after saved/clean source inspection. No engine is left
open. The archive contains {index['payloads']:,} hash-verified payloads totaling {index['bytes']:,} bytes.

{next_step}

![Grove before planting](before-grove.png)
![Saved ferns in the grove](saved-grove.png)
![Saved shrubs around shore rocks](saved-shore.png)
'''
    path.write_text(data.replace(anchor, replacement))
    print('Updated audit, runtime/status documents and three shared authority documents.')


if __name__ == '__main__':
    main()

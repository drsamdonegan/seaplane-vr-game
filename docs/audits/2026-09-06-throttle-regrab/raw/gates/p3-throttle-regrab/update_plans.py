from pathlib import Path
import re
p=Path('../Seaplanes/docs/goals/GAME-PLAN.md');s=p.read_text(encoding='utf-8')
old='It is currently the only selected campaign with complete current bindings; the other five retain historical results only.'
new='The later [moving throttle target correction](../../../seaplane-vr-game/docs/audits/2026-09-06-throttle-regrab/README.md) makes acquisition follow the retained18cm lever rail, with native math/editor Journey tests and saved MCP bindings verified. Physical tracked-hand interaction remains unverified. All six rendered campaigns now require current bindings after the source change; prior native passes remain historical.'
assert old in s
p.write_text(s.replace(old,new,1),encoding='utf-8',newline='')
p=Path('../Seaplanes/docs/goals/GAME-STATE.md');s=p.read_text(encoding='utf-8')
active='ACTIVE: codex session 01a06e5e 2026-09-06 — root owns G/S and serial MCP; no agents. Pass3.G moving-throttle-target source/math/binding correction scoped PASS1/3. Build and9/9 editor Journey tests pass; fresh MCP20212 verifies unchanged world/all1079 Content, editor exited. Physical Sense re-grab/moving controls remain unverified. Next populated departure/moving instruments in H/G, then return/capture/lower/exit and compliant mooring. Six rendered campaigns require current source bindings; prior passes retained. F detail, E water and old Pass2 gangway/startup remain PARKED3/3. Full goal active.'
s=re.sub(r'^ACTIVE:.*$',active,s,count=1,flags=re.M)
note='''
**Pass3.G throttle target checkpoint:** Actual saved rail18cm versus static acquisition radius12cm meant the full-power lever lay beyond its idle grab target. Shared ThrottlePose now drives acquisition and presentation; hand delta projects onto the authored rail. Retains0.75/0.25 hysteresis, release barriers,12cm acquisition,4cm clearance query and60cm hard travel from idle. Native regression reproduces the old mismatch, checks five retained settings/no jump,9cm pull to half power, transverse motion, clamps and a banked/moving body basis. Build1 PASS48.19s/8actions; focused PresentationMath1 PASS0.008048s; broader9/9 editor Journey PASS0warnings/errors. Provenancec934e862 validates after work. Fresh serial MCP20212 AUDIT1 reads the actual CockpitClose_V1/Throttle direct PhysicsBody parent/nonphysical state, idle origin approximately(120.000008,-45,40)cm, matching18cm presenter/explorer travel and12cm reach; full saved world/all1079 Content unchanged, productionff410933. Derived rail rows are predictions, not tracked-hand observations. Editor normal close ignored, then only verified-clean owned PID terminated; no owned process remains. No asset/screenshot/new package/physical grip loop/moving-flight/AAA/device acceptance. Current six rendered receipts all UNVERIFIED against new source inventory; native historical passes preserved without repeat. Next populated departure/moving gauges and real tracked-control acceptance. Audit G/docs/audits/2026-09-06-throttle-regrab is being retained and committed; six unrelated tracked modifications preserved.

'''
s=s.replace(active+'\n',active+'\n'+note,1)
p.write_text(s,encoding='utf-8',newline='')

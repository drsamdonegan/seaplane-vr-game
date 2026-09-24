from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3];B=R/'gates/journey-package/build-new-island-reflection-filter-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
text=(B/'build.log').read_text(encoding='utf-8-sig',errors='replace');p=read(B/'build-process.json');assert p['result']=='PASS' and p['native_exit_code']==0
summary=[x for x in text.splitlines() if 'LogInit: Display:' in x and ('Warning:' in x or 'Error:' in x or 'Success -' in x)]
assert not any('Error:' in x for x in summary);assert 'BUILD SUCCESSFUL' in text
r=dict(result='BUILD_SUCCEEDED_WARNINGS_RECORDED',native_exit_code=0,summary=summary,scope='Native build/cook completed. Warnings retained for review; no headset or played journey acceptance.',whole_goal_accepted=False)
(H/'build-warning-review.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))

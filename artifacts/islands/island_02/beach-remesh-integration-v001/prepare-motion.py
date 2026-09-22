"""Prepare bounded native review helpers from the retained serial capture workflow."""
from pathlib import Path
import json
H=Path(__file__).parent;old=H.with_name('shore-review-v001')
for name in ('motion.py','capture-motion.py'):
 p=H/name
 assert not p.exists()
 text=(old/name).read_text().replace('SHORE_REVIEW1','BEACH_REMESH1')
 if name=='motion.py':
  text=text.replace("N.module('make_navigation_scene').C.equal(observe(),s['after']", "N.module('make_navigation_scene').C.equal(norm(observe()),norm(s['after'])")
  text=text.replace('import time,math,json,traceback,os,runpy','import time,math,json,traceback,os,runpy,re\ndef norm(w):return json.loads(re.sub(r\'0x[0-9A-Fa-f]+\',\'ADDR\',json.dumps(w)))')
 p.write_text(text,encoding='utf-8')
(H/'motion-config.json').write_text(json.dumps(dict(waterline=dict(first=[20,205,1.4],last=[18,216,1.7],aim=[18,232,2.5]),wall=dict(first=[18,170,2.4],last=[18,170,2.4],aim=[65,175,4])),indent=2)+'\n')

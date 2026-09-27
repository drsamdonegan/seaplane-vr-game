"""Reuse verified native step protocol with a unique-pose sweep through the sky seam."""
from pathlib import Path
H=Path(__file__).parent
source=(H.with_name('cliff-light-even-v001')/'prepare-motion.py').read_text()
source=source.replace('home-island-refresh-2','new-island-sky-seam-1').replace('runtime-aaa181-even-motion-1','runtime-aaa182-sky-motion-1')
old="u=i/(count-1);local=mix([-20,212,2.6],[-12,208,2.6],u);target=mix([-65,170,9],[0,105,8],u*u*(3-2*u));p=world(local);aim=world(target);d=[aim[j]-p[j] for j in range(3)]"
new="u=i/(count-1);p=[245200+100*u,329600,260];yaw=math.radians(-125+35*u);pitch=math.radians(8+8*u);d=[math.cos(pitch)*math.cos(yaw),math.cos(pitch)*math.sin(yaw),math.sin(pitch)]"
assert source.count(old)==1
source=source.replace(old,new)
(H/'executed-motion-preparation.py').write_text(source)
exec(compile(source,str(H/'executed-motion-preparation.py'),'exec'))

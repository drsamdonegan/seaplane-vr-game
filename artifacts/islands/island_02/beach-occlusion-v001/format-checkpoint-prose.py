from pathlib import Path
H=Path(__file__).parent;R=H.parents[3]
replacements={
 'actual1855stone':'actual 1,855 stone','5890receiving':'5,890 receiving','distance.30m':'distance 0.30 m','4096x2048,32samples':'4096 × 2048, 32 samples',
 'across593actors:3terrain and4dry-stone':'across 593 actors: 3 terrain and 4 dry-stone','underSM5limits':'under SM5 limits','1855placements':'1,855 placements','599submerged':'599 submerged','1162plants':'1,162 plants','199protectedfiles':'199 protected files','7unrelated':'7 unrelated','Save8032/fresh14960':'Save 8032 / fresh 14960',
 'all18TwigContinuity':'all 18 TwigContinuity','rejected01assets':'rejected 01 assets','44native':'44 native','only3/23/41':'only 3/23/41','finalAAA':'final AAA','difference\n+.1868/255':'difference\n+0.1868/255','ABAB,600frames':'ABAB, 600 frames','GPU8.2714':'GPU 8.2714','496draws':'496 draws','all7,':'all 7,','Packaged600frame':'Packaged 600-frame','VR90Hz':'VR 90 Hz','maximum37.0187ms':'maximum 37.0187 ms','despite3.81645ms':'despite 3.81645 ms','4.1513ms':'4.1513 ms',
 'given1855':'given 1,855','gives1855exact':'gives 1,855 exact','OptiX01kernel':'OptiX01 kernel','CUDA02is':'CUDA02 is','PREPARE1 Path':'PREPARE1 Path','PREPARE3 exceededSM5sampler16':'PREPARE3 exceeded SM5 sampler 16','owned18228editor/6944worker':'owned editor 18228 / worker 6944','Fresh8032/PREPARE4':'Fresh 8032 / PREPARE4','cleanup202':'cleanup 202','restoration/exit0':'restoration / exit 0','Fresh4launch':'Fresh launch 4','then14960started':'then 14960 started','31completed':'31 completed','5completed':'5 completed','AAA13/AAA35controls':'AAA13/AAA35 controls',
 'verified109ef903':'verified 109ef903','1855dry':'1,855 dry','only(3terrain/4stone),6savedpackages;593actors':'only (3 terrain / 4 stone), 6 saved packages; 593 actors','master/18tree':'master / 18 tree','plants/currentwind':'plants / current wind','6savedpackages':'6 saved packages','and7unrelated':'and 7 unrelated','Native44motionframes':'Native 44 motion frames','ABAB600frames perphase':'ABAB 600 frames per phase','239raw entries/16actually':'239 raw entries / 16 actually','OptiX01and':'OptiX01 and','all1855centres':'all 1,855 centres','Relocated31':'Relocated 31','build/5runtime':'build / 5 runtime','hashes/originalpaths':'hashes / original paths','AAA13/AAA35failure':'AAA13/AAA35 failure','239raw evidence':'239 raw evidence','16actually viewed':'16 actually viewed','3bindings':'3 bindings',
}
def clean(s):
 for a,b in replacements.items():s=s.replace(a,b)
 return s
for p in (H/'AUTHORING.md',R/'docs/audits/new-island/2026-09-20-beach-occlusion/README.md',H/'write-checkpoint.py'):
 p.write_text(clean(p.read_text()))
p=R/'docs/goals/GAME-STATE.md';s=p.read_text();end=s.index('**Delivered AAA-40');p.write_text(clean(s[:end])+s[end:])

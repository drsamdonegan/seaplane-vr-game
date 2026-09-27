from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3]
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');a=s.index('**AAA216 IN PROGRESS');b=s.index('**AAA215 DELIVERED',a)
text='''**AAA216 IN PROGRESS — natural upper home-coast structure.**
Previous delivered commit:eae0ac6292d9abd527592160f12fe4478a24ef64.
H216=artifacts/islands/island_02/home-rim-geology-v001 (D-backed).
H215 remains the saved map and selected home-rim-joins-1 package. No flight tests.
Sources01..10 rejected after clay review (pinched folds, seams, regular bedding).
Source11 looked promising in clay; Source12 compacted unused vertices with exact
geometry/normals. Both were saved/reopened. Native Source12 trial used two meshes,
five LODs each and6render/query/physical bindings.26float32zero-area upper faces
were stripped exactly as predicted;1272915upper/573061lower render triangles.
Three actual native trial12 views reviewed: broad rock face improves but soil lip
has torn/angular joins and unsupported trees. NOT accepted for delivery.
34potential roots flagged; ROOT_PLAN/ROOT_APPLY were NOT run. No map or asset save.
Editor4200 baseline restored/reloaded and trial meshes deleted. First rollback
checked effective materials instead of exact override arrays; fixed. The close
then referenced a stale World after reload; readonly close completed after exact
world check. Close receipt exists; transport ended during shutdown. Editor closed.
Blender20820 now owns source revision through official MCP (blender-final-owner.json).
Source14 reconstructs ordered lip and fades its displacement into retained soil
over6m; source operation running. Its fixed triangle orientation must be corrected
for the descending angular contour before export/native review. No deliveries yet.
Source13 root-recipe helper is only prepared; must be updated to the eventual
chosen source/actual tree adjustments. Prepared root plan must be rerun against
new geometry, including newly affected lip trees. H216/REVIEW.md owns rejections.
Dispatcher temporarily routes RIM_GEO1 to H216; restore dispatcher-before.py exact
before any package/finish. Preserve94original assets/19unrelated files. Broader
both-island AAA goal remains active; shoreline/water angular joins still queued.

'''
p.write_text(s[:a]+text+s[b:],encoding='utf-8')
with (H/'REVIEW.md').open('a',encoding='utf-8') as f:f.write('''
Sources11/12: two clay11 views and three native trial12 views personally inspected.
The broad upper face improves, but rim_top shows torn/angular soil joins and
several trees lose support. Native12 rejected, restored exact H215 world and
removed the two trial meshes. No native save or launcher change. Source14 revises
the top contour instead of preserving its self-overlapping lip.
''')
print('H216 checkpoint updated; H215 remains delivery.')

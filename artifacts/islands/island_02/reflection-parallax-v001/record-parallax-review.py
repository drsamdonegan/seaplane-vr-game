from pathlib import Path
import json,hashlib
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
rows=read(H/'comparisons.json')['finals'];assert len(rows)==9
findings={
 ('Original','inside'):'Pale rectangular patch has straight side/bottom edges beneath the arch. Ripples and wall reflections overlay it; cliff caustics remain clear.',
 ('Original','frame20'):'Smooth submerged arch-foot join with caustics remains; broad pale reflection covers the right-hand water.',
 ('Original','down'):'Rounded wet corner and surrounding teal bed remain continuous; this crop does not include the main rectangular opening patch.',
 ('NoLagoonReflection01','inside'):'Removing only lagoon cubemap radiance leaves the same sharply bounded quadrilateral, now dark blue. The defect is not produced solely by the cubemap or its parallax lookup.',
 ('NoLagoonReflection01','frame20'):'Bright surface reflections vanish while underwater stone and caustics become clearer. The smooth terrain join remains.',
 ('NoLagoonReflection01','down'):'Surface reflection contribution darkens, while underlying geometry and caustics retain their continuity.',
 ('Unprojected01','inside'):'The reflected opening shifts/narrows and darkens around its edges, but the straight quadrilateral boundary remains. Removing parallax is not a solution.',
 ('Unprojected01','frame20'):'Surface reflection pattern moves and changes scale without resolving a geometry defect; underwater join remains continuous.',
 ('Unprojected01','down'):'Reflected pattern changes, with the rounded underlying corner preserved. This control provides no evidence of fixing the rectangular artifact.'}
for row in rows:
 p=H/(row['variant']+'-'+row['view']+'.png');assert sha(p)==row['sha256'];row['finding']=findings[(row['variant'],row['view'])]
out=dict(result='NINE_PARALLAX_ORIGINALS_VISUALLY_REVIEWED',opened_frames=rows,
 conclusion='Rectangle persists without local cubemap radiance and without ellipsoid positioning; do not promote either diagnostic. Inspect water/underlying seabed contribution next.',
 limitations='Stationary native views with unlocked water/caustic phase; no numerical pixel-difference claim, moving or performance acceptance.',whole_goal_accepted=False)
(H/'parallax-visual-review.json').write_text(json.dumps(out,indent=2)+'\n')

from pathlib import Path
import json,hashlib
H=Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
names=['rim_coast','root_outer_wide','rim_top','home_aerial','home_water','small_aerial','small_beach','edge_contact_1','edge_contact_2','edge_contact_3']
review=dict(reviewed=True,native_accepted_for_delivery=True,acceptance_scope='Incremental upper home-coast reconstruction and affected tree reseating only; not completion of NI-AAA.',source_version='17',native_views_reviewed=[dict(file='roots17-'+n+'.png',sha256=sha(H/('roots17-'+n+'.png'))) for n in names],packaged_review_pending=True,packaged_views_reviewed=[],observations=[
 'The exposed upper home coast has more continuous limestone structure and fewer inflated folds than H215.',
 'Source12 native trial was rejected for torn soil joins and suspended trees; Source17 improves the lip and its stone/soil transition.',
 '93 tree translations place affected trees back on nearby supported ground; three additional close views inspect the largest corrections outside the central rim view.',
 'The count, crowns, rotations, scales, existing root deformation and materials of the home trees remain unchanged.',
 'Home and compact-island aerial/lagoon views retain their accepted broad composition.',
 'Thin angular soil/stone facets remain at some crest contacts, and the upper bedding still needs greater natural variation.',
 'Angular beach/water joins on both islands remain visible and are the next art priority.'
 ],static_contacts=json.loads((H/'contacts-final.json').read_text())['result'],flight_tests=False,whole_goal_accepted=False)
(H/'visual-review.json').write_text(json.dumps(review,indent=2))
source=json.loads((H/'source17.json').read_text());source['root_recipe_pending']=True;source['root_recipe_file']='root-actual.json';(H/'source-final.json').write_text(json.dumps(source,indent=2))
with (H/'REVIEW.md').open('a',encoding='utf-8') as f:f.write('''
Sources15 and16: three clay views each inspected. Source16 replaces 1,052,960
strip faces with118,088faces by stitching unequal boundaries to regular interior
rings. Source17 removes unused vertices only (338,069upper/573,061lower faces).
Three native trial17 views inspected, then ten roots17 final views. The lip is
more continuous and93unsupported/changed-support tree positions are corrected.
Three added close views inspect the largest outer corrections.96static cliff
contacts PASS (max0.004476cm error). This is an accepted incremental improvement,
not whole AAA approval. Thin angular crest facets and too-uniform bedding remain;
both-island beach/water angular joins are the next priority. No flight testing.
''')
print('Ten native final views recorded; source root recipe pending Blender bind.')

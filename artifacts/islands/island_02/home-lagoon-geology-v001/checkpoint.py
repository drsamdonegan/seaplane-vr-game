"""Record the reviewed saved source/native increment and reproduce its hashes."""
from pathlib import Path
import hashlib,json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
save=json.loads((H/'aaa201-save.json').read_text());assert save['result']=='LAGOON_GEOMETRY_SAVED_AND_REOPENED_EXACT'
mapfile=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
assert sha(mapfile)==save['map_sha256']
files=list((R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/HomeLagoonGeology_V1Trial').glob('*.uasset'));assert len(files)==1
report=dict(result='REVIEWED_LAGOON_INCREMENT_SAVED',map_sha256=sha(mapfile),packages={p.relative_to(R).as_posix():sha(p) for p in files},source_blends={'HomeLagoonFaired.blend':sha(H/'HomeLagoonFaired.blend')},flight_tests=False,full_AAA_accepted=False)
(H/'saved-manifest.json').write_text(json.dumps(report,indent=2))
review=dict(result='NATIVE_LAGOON_INCREMENT_REVIEWED',reviewed=True,native_views_reviewed=['preview-home_water.png','preview-home_garden.png','preview-home_aerial.png','persisted-home_water.png','persisted-home_garden.png','persisted-home_aerial.png'],findings=['Finer broken horizontal ledges improve the central wall behind the jetty.','No new open shoreline or outer rim gap observed in reviewed views.','Native material and neighbouring broad cliff forms retain some oversized folds; remaining walls require further art work.','Home canopy remains dense with visible distant repetition; small island remains the benchmark.'],source_rejected=['Direct displacement of old triangles produced jagged edges; replaced by regular core and fixed-boundary band.'],packaged_review_pending=True,full_AAA_accepted=False,user_visual_approval=False,flight_tests=False,performance_qualified=False)
(H/'visual-review.json').write_text(json.dumps(review,indent=2))
print(report)

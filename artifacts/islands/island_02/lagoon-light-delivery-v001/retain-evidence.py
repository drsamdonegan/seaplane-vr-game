"""Retain completed delivery receipts without claiming uninspected visual results."""
from pathlib import Path
import shutil,json
H=Path(__file__).parent;R=H.parents[3]
for folder,prefix in [(R/'gates/journey-package/build-new-island-lagoon-light-1','build'),(R/'gates/journey-package/runtime-soft-light-review-1','runtime'),(R/'gates/journey-package/runtime-soft-light-motion-1','motion')]:
 for p in folder.iterdir():
  if p.is_file() and p.suffix in ('.json','.log','.txt','.png'):
   shutil.copy2(p,H/(prefix+'-'+p.name))
 for p in (folder/'User/Saved/Profiling/CSV').glob('*.csv'):shutil.copy2(p,H/('runtime-'+p.name))
print('Existing completed-run evidence copied; visual review is separate.')

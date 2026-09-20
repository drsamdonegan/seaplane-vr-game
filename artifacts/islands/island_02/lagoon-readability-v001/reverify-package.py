"""Recheck the complete current source/cook/archive after the packaged camera run."""
from pathlib import Path
import sys,json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
sys.path.insert(0,str(R/'scripts/game'))
from journey_package_check import check_package
p=R/'gates/journey-package/build-new-island-lagoon-readability-1/package.json'
package=check_package(p)
receipt=dict(result='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED',archive=package['archive'],package_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),scope='Complete source inventory, native build receipts, loose cook and IoStore response, staged/archive hashes exact after runtime review. Includes saved lagoon reflection data. No flight/taxi/headset/final AAA acceptance.')
(H/'package-reverified.json').write_text(json.dumps(receipt,indent=2))
print(json.dumps(receipt))

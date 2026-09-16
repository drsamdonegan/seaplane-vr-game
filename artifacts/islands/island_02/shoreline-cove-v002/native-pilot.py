"""Reuse qualified low shore and review its material cost and moving appearance."""
from pathlib import Path
import runpy
H=Path(__file__).parent
def main(N,mode,run_id):
    if mode.startswith('RUNTIME_'):
        return runpy.run_path(str(H/'runtime-native.py'))['main'](N,mode.removeprefix('RUNTIME_'),run_id)
    if mode.startswith('MATERIAL_'):
        return runpy.run_path(str(H/'material-reuse.py'))['main'](N,mode.removeprefix('MATERIAL_'),run_id)
    return runpy.run_path(str(H.with_name('shoreline-cove-v001')/'native-pilot.py'))['main'](N,mode,run_id)

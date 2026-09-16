from pathlib import Path
import runpy
def main(N,mode,run_id):
    if mode.startswith('RUNTIME_'):
        return runpy.run_path(str(Path(__file__).parent/'runtime-native.py'))['main'](N,mode.removeprefix('RUNTIME_'),run_id)
    return runpy.run_path(str(Path(__file__).parent/'candidate-native.py'))['main'](N,mode,run_id)

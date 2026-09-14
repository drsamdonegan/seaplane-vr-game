"""Dispatch the versioned one-cliff source pilot."""
import importlib.util
def main(N,mode,run_id):
    path=N.ROOT/'artifacts/islands/island_02/rock-patch-v007/native-pilot.py'
    spec=importlib.util.spec_from_file_location('_rock_patch_pilot_v7',path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module.main(N,mode,run_id)

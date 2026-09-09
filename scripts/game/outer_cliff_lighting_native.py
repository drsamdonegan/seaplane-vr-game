"""Bind the shared serial workflow to one exact outer-cliff source batch."""
from pathlib import Path
import importlib.util
ROOT=Path(__file__).resolve().parents[2]


def settings(group):
    assert group in ['nav','rear_l']
    rear=group=='rear_l'
    return dict(SOURCE=ROOT/'artifacts/environment/outer-cliff-lighting-v1'/group,
                DEST='/Game/SeaplaneVR/Environment/OuterCliffLighting_'+('RearL' if rear else 'Nav')+'_V1',
                ORIGINAL_ROOT='/Game/SeaplaneVR/Environment/LagoonReshape_V1' if rear else '/Game/SeaplaneVR/Island/NavRuntime_V1',
                PROFILE=ROOT/'scripts/game'/('outer_cliff_lighting_'+group+'_profile.json'),
                EXPECTED_GROUPS=1 if rear else 6,EXPECTED_SECTORS=20 if rear else 71,
                RESULT_PREFIX='OUTER_REAR_L' if rear else 'OUTER_NAV')


def main(group,mode,run_id):
    scene=mode.startswith('SCENE_');file='cove_lighting_scene.py' if scene else 'cove_lighting_native.py'
    spec=importlib.util.spec_from_file_location('_outer_lighting_operation',ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    return m.main(mode[6:] if scene else mode,run_id,settings(group))

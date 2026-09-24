"""Bound the shared single-surface lighting workflow to the diagnosed rear ridge."""
from pathlib import Path
import importlib.util
ROOT=Path(__file__).resolve().parents[2]


def main(mode,run_id):
    scene=mode.startswith('SCENE_')
    file='cliff01_lighting_scene.py' if scene else 'cliff01_lighting_native.py'
    spec=importlib.util.spec_from_file_location('_ridge_lighting_operation',ROOT/'scripts/game'/file)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    m.BASE=ROOT/'gates/mcp/cove-lm-v2-scene-fresh-close-1'
    m.SOURCE=ROOT/'artifacts/environment/ridge-lighting-v1'
    m.DEST='/Game/SeaplaneVR/Environment/RidgeLighting_V1'
    m.EXPECTED_SECTORS=11;m.PREFIX='ridge-lm';m.RESULT_PREFIX='RIDGE'
    if scene:
        m.REVIEW_PREFIX='ridge';m.TAG='ridge-lighting'
        m.ACTOR='/Game/SeaplaneVR/Maps/L_IslandJourney_V1.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_241'
    else:
        m.ORIGINAL='/Game/SeaplaneVR/Environment/LagoonReshape_V1/SM_NAV_RearRidge'
        m.ORIGINAL_TRIANGLES=27164
    return m.main(mode[6:] if scene else mode,run_id)

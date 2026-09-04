"""Create MPC_Water, the parameter collection the sea material reads (GAME-RUNBOOK P0.E1 step 2).

All neutral in Pass 0 (amplitude 0): the binding exists so Pass 1's Gerstner lands in one
place -- the C++ provider writes the same wave table here that it evaluates itself.
Idempotent. Run under run_ue.ps1 (commandlet is fine; -NullRHI ok).
"""
import unreal

PKG = "/Game/SeaplaneVR/Water"
PATH = PKG + "/MPC_Water"
SCALARS = [("WaveAmplitude", 0.0), ("WaveLength", 1000.0), ("WaveSpeed", 0.0),
           ("WaveSteepness", 0.0), ("Time", 0.0), ("CoveCalm", 1.0)]
VECTORS = [("WaveDir", (1.0, 0.0, 0.0, 0.0)), ("CoveCentreCm", (0.0, 0.0, 0.0, 0.0))]

mpc = unreal.EditorAssetLibrary.load_asset(PATH)
if mpc is None:
    mpc = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        "MPC_Water", PKG, unreal.MaterialParameterCollection,
        unreal.MaterialParameterCollectionFactoryNew())
if mpc is None:
    raise SystemExit("could not create %s" % PATH)

existing_s = {str(p.get_editor_property("parameter_name")): p
              for p in (mpc.get_editor_property("scalar_parameters") or [])}
existing_v = {str(p.get_editor_property("parameter_name")): p
              for p in (mpc.get_editor_property("vector_parameters") or [])}
scalars, vectors = [], []
for name, default in SCALARS:
    p = existing_s.get(name) or unreal.CollectionScalarParameter()
    p.set_editor_property("parameter_name", name)
    if name not in existing_s:
        p.set_editor_property("default_value", float(default))
    scalars.append(p)
for name, default in VECTORS:
    p = existing_v.get(name) or unreal.CollectionVectorParameter()
    p.set_editor_property("parameter_name", name)
    if name not in existing_v:
        p.set_editor_property("default_value", unreal.LinearColor(*default))
    vectors.append(p)
mpc.set_editor_property("scalar_parameters", scalars)
mpc.set_editor_property("vector_parameters", vectors)
ok = unreal.EditorAssetLibrary.save_asset(PATH)
print("MPC_WATER saved=%s scalars=%d vectors=%d" % (ok, len(scalars), len(vectors)))

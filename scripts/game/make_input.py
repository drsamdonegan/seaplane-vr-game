"""Create the Enhanced Input assets the aircraft binds by path (GAME-RUNBOOK P0.H1 / P0.I1).

/Game/SeaplaneVR/Input/IA_Pitch, IA_Roll, IA_Yaw, IA_Throttle (Axis1D), IA_Reset, IA_EngineToggle,
IA_Recenter (Boolean), and IMC_Gamepad with gamepad + keyboard fallback mappings. Names are the
spec's section 10 names. Idempotent: existing assets are reused, mappings rebuilt.
Run under run_ue.ps1 (commandlet, -NullRHI fine). ASeaplaneAircraft logs a warning and flies only
by the scripted pilot until these exist.
"""
import unreal

PKG = "/Game/SeaplaneVR/Input"
AXIS = unreal.InputActionValueType.AXIS1D
BOOL = unreal.InputActionValueType.BOOLEAN
ACTIONS = [("IA_Pitch", AXIS), ("IA_Roll", AXIS), ("IA_Yaw", AXIS), ("IA_Throttle", AXIS),
           ("IA_Reset", BOOL), ("IA_EngineToggle", BOOL), ("IA_Recenter", BOOL)]
# (action, key name, negate). Stick forward (Gamepad_LeftY +) = nose DOWN, so pitch is negated.
MAPPINGS = [
    ("IA_Pitch", "Gamepad_LeftY", True), ("IA_Roll", "Gamepad_LeftX", False),
    ("IA_Yaw", "Gamepad_RightShoulder", False), ("IA_Yaw", "Gamepad_LeftShoulder", True),
    ("IA_Throttle", "Gamepad_RightTriggerAxis", False), ("IA_Throttle", "Gamepad_LeftTriggerAxis", True),
    ("IA_Reset", "Gamepad_FaceButton_Top", False), ("IA_EngineToggle", "Gamepad_FaceButton_Right", False),
    ("IA_Recenter", "Gamepad_Special_Right", False),
    # keyboard fallback
    ("IA_Pitch", "S", False), ("IA_Pitch", "W", True), ("IA_Roll", "D", False), ("IA_Roll", "A", True),
    ("IA_Yaw", "E", False), ("IA_Yaw", "Q", True), ("IA_Throttle", "Up", False), ("IA_Throttle", "Down", True),
    ("IA_Reset", "R", False), ("IA_EngineToggle", "I", False), ("IA_Recenter", "Home", False),
]

tools = unreal.AssetToolsHelpers.get_asset_tools()
actions = {}
for name, vtype in ACTIONS:
    path = "%s/%s" % (PKG, name)
    ia = unreal.EditorAssetLibrary.load_asset(path)
    if ia is None:
        ia = tools.create_asset(name, PKG, unreal.InputAction, unreal.InputActionFactory())
    ia.set_editor_property("value_type", vtype)
    unreal.EditorAssetLibrary.save_asset(path)
    actions[name] = ia

imc_path = PKG + "/IMC_Gamepad"
imc = unreal.EditorAssetLibrary.load_asset(imc_path)
if imc is None:
    imc = tools.create_asset("IMC_Gamepad", PKG, unreal.InputMappingContext, unreal.InputMappingContextFactory())

mappings = []
for action, key_name, negate in MAPPINGS:
    key = unreal.Key()
    key.set_editor_property("key_name", key_name)
    m = unreal.EnhancedActionKeyMapping()
    m.set_editor_property("action", actions[action])
    m.set_editor_property("key", key)
    if negate:
        neg = unreal.new_object(unreal.InputModifierNegate, outer=imc)
        m.set_editor_property("modifiers", [neg])
    mappings.append(m)
imc.set_editor_property("mappings", mappings)
ok = unreal.EditorAssetLibrary.save_asset(imc_path)
print("INPUT_ASSETS actions=%d mappings=%d saved=%s" % (len(actions), len(mappings), ok))

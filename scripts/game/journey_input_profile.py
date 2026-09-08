"""Canonical journey asset recipe; OpenXR bindings are candidates until a Sense device test.

Only the Oculus Touch interaction profile is suggested, allowing the runtime to emulate
an unsupported device instead of mixing incomplete controller profiles. Grip/Aim poses
remain the engine's motion sources. Source: Epic OpenXR Input documentation and installed
UE 5.8 InputCoreTypes.cpp. This recipe is not proof of PSVR2 bindings.
"""

PACKAGE = "/Game/SeaplaneVR/Input/Journey"
ACTIONS = (
    ("Move", "AXIS2D"), ("Turn", "AXIS2D"), ("TeleportAim", "AXIS2D"),
    ("TeleportCommit", "BOOLEAN"), ("Jump", "BOOLEAN"),
    ("GrabLeft", "AXIS1D"), ("GrabRight", "AXIS1D"),
    ("UseLeft", "AXIS1D"), ("UseRight", "AXIS1D"),
    ("Menu", "BOOLEAN"), ("Recenter", "BOOLEAN"),
    ("FlightPitchRoll", "AXIS2D"), ("FlightYaw", "AXIS1D"), ("Throttle", "AXIS1D"),
    ("TrimUp", "BOOLEAN"), ("TrimDown", "BOOLEAN"), ("QuickStart", "BOOLEAN"),
    ("MoorToggle", "BOOLEAN"), ("ExitVehicle", "BOOLEAN"), ("Reset", "BOOLEAN"),
)
CONTEXTS = (
    ("VRGlobal", "IMC_VR_Global"), ("VROnFoot", "IMC_VR_OnFoot"),
    ("VRCockpit", "IMC_VR_Cockpit"), ("DesktopFlight", "IMC_DesktopFlight"),
    ("UI", "IMC_UI"), ("Debug", "IMC_Debug"),
)
# Each row: semantic action, engine key, ordered mapping modifiers.
# Axis1D keys enter X; swizzle_y routes them into Y. Pitch-positive means pull/nose-up.
MAPPINGS = {
    "VRGlobal": [
        ("GrabLeft", "OculusTouch_Left_Grip_Axis", []),
        ("GrabRight", "OculusTouch_Right_Grip_Axis", []),
        ("UseLeft", "OculusTouch_Left_Trigger_Axis", []),
        ("UseRight", "OculusTouch_Right_Trigger_Axis", []),
        ("Menu", "OculusTouch_Left_Menu_Click", []),
        ("Recenter", "OculusTouch_Left_Thumbstick_Click", []),
        ("UseRight", "F", []), ("UseRight", "Gamepad_FaceButton_Bottom", []),
        ("UseLeft", "LeftMouseButton", []),
        ("GrabLeft", "LeftShift", []), ("GrabRight", "RightMouseButton", []),
        ("Menu", "Escape", []), ("Menu", "Gamepad_Special_Left", []),
        ("Recenter", "Home", []), ("Recenter", "Gamepad_Special_Right", []),
    ],
    "VROnFoot": [
        ("Move", "OculusTouch_Left_Thumbstick_2D", ["deadzone"]),
        ("Turn", "OculusTouch_Right_Thumbstick_2D", ["deadzone"]),
        ("Jump", "OculusTouch_Right_A_Click", []),
        ("Move", "W", ["swizzle_y"]), ("Move", "S", ["negate", "swizzle_y"]),
        ("Move", "D", []), ("Move", "A", ["negate"]),
        ("Move", "Gamepad_Left2D", ["deadzone"]),
        ("Turn", "Gamepad_Right2D", ["deadzone"]), ("Jump", "SpaceBar", []),
        ("Jump", "Gamepad_FaceButton_Top", []),
    ],
    # Legacy serialized inventory. Native VR no longer installs this context;
    # flight is operated through cockpit hardware. Kept for asset compatibility.
    "VRCockpit": [
        ("FlightPitchRoll", "OculusTouch_Right_Thumbstick_2D", ["deadzone", "negate_y"]),
        ("FlightYaw", "OculusTouch_Left_Thumbstick_X", ["deadzone"]),
        ("Throttle", "OculusTouch_Left_Thumbstick_Y", ["deadzone"]),
        ("QuickStart", "OculusTouch_Right_A_Click", []),
        ("MoorToggle", "OculusTouch_Left_X_Click", []),
        ("TrimUp", "OculusTouch_Right_B_Click", []),
        ("TrimDown", "OculusTouch_Left_Y_Click", []),
        ("ExitVehicle", "OculusTouch_Right_Thumbstick_Click", []),
    ],
    "DesktopFlight": [
        ("FlightPitchRoll", "Gamepad_Left2D", ["deadzone", "negate_y"]),
        ("FlightPitchRoll", "W", ["negate", "swizzle_y"]),
        ("FlightPitchRoll", "S", ["swizzle_y"]),
        ("FlightPitchRoll", "A", ["negate"]), ("FlightPitchRoll", "D", []),
        ("FlightYaw", "Q", ["negate"]), ("FlightYaw", "E", []),
        ("FlightYaw", "Gamepad_LeftShoulder", ["negate"]),
        ("FlightYaw", "Gamepad_RightShoulder", []),
        ("Throttle", "Up", []), ("Throttle", "Down", ["negate"]),
        ("Throttle", "Gamepad_RightTriggerAxis", []),
        ("Throttle", "Gamepad_LeftTriggerAxis", ["negate"]),
        ("QuickStart", "I", []), ("QuickStart", "Gamepad_FaceButton_Right", []),
        ("MoorToggle", "M", []), ("ExitVehicle", "X", []),
        ("ExitVehicle", "Gamepad_FaceButton_Left", []),
        ("TrimUp", "PageUp", []), ("TrimDown", "PageDown", []),
    ],
    "UI": [
        ("Reset", "R", []), ("Reset", "Gamepad_FaceButton_Top", []),
        ("Reset", "OculusTouch_Right_B_Click", []),
    ],
    "Debug": [],
}
RESET_HOLD_SECONDS = 1.5
DEADZONE = (0.18, 1.0)
CUMULATIVE_ACTIONS = ("Move", "FlightPitchRoll", "FlightYaw", "Throttle")
# Reuse registered sources from the same existing Touch emulation candidate.
# Both right-stick actions are in one context; Enhanced Input consumes those
# keys only after processing that context. Runtime aim suppresses snap turning.
TELEPORT_MAPPINGS = [
    ("TeleportAim", "T", ["swizzle_y"]), ("TeleportCommit", "Enter", []),
    ("TeleportAim", "Gamepad_LeftShoulder", ["swizzle_y"]), ("TeleportCommit", "Gamepad_RightShoulder", []),
    ("TeleportAim", "OculusTouch_Right_Thumbstick_2D", ["deadzone"]),
    ("TeleportCommit", "OculusTouch_Right_Thumbstick_Click", []),
]
MAPPINGS["VROnFoot"] += TELEPORT_MAPPINGS
UNBOUND_RESERVED = ()
RUNTIME_UNIMPLEMENTED_AT_RECIPE = ()  # Runtime routing exists; device/journey acceptance remains separate.

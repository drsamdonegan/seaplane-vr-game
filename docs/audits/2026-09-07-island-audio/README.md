# Island audio, 7 September 2026

Added and saved six island SoundWaves under `/Game/SeaplaneVR/Audio/Island_V1`. The initial native registry inventory contained only three unrelated template sounds: `Fire_Cue`, `Fire01` and `FirstPersonTemplateWeaponFire02`. There was no island or aircraft sound implementation.

Recordings, creator credits, CC0 source pages, original preview bytes and SHA256 hashes are in [the audio source bundle](../../../artifacts/audio/island-v1/README.md). These are processed HQ MP3 previews, not lossless source recordings. [The 42-second selection preview](../../../artifacts/audio/island-v1/Island_sound_selection_preview.wav) is an offline montage, not a gameplay recording.

The native `USeaplaneIslandAudioSubsystem` activates only on `L_IslandJourney_V1`. It creates six managed components and reads the listener, actual visible tree placements and completed engine telemetry. It never writes player controls or aircraft physics, or places saved actors. Runtime behaviour:

- Shallow waves follow the nearest segment of the accepted beach waterline. There are 78 simplified edges, within 25 cm of the source polyline; the source basis is converted from baked Blender metres to Unreal centimetres. The source beach shoreline survived the later lagoon reshape unchanged.
- Quiet breeze fades beyond the island. Foliage rustles at the nearest actual tree crown. Native distance attenuation is configured for waves, leaves, birds and engine.
- A short bird call plays at a nearby tree every 16–35 game seconds, with small pitch variation and a deterministic stream. Calls are separate from the looping wind layer.
- Prime/crank starts the engine one-shot once. Solved running RPM controls the running loop's pitch and volume; shutdown retains sound during rotor coast and fades at rest. Startup does not play automatically on spawn. The recording is a generic propeller effect, not calibrated S.21 audio.

`DefaultGame.ini` contains the mix and shoreline settings and explicitly includes the audio directory when cooking. The portable [handoff manifest](../../../artifacts/audio/island-v1/handoff.json) lists exactly 11 runtime/test/config/asset files with hashes for the controls task. Its config overlay must be merged into existing settings, preserving `.ShoreSegments` entries: Unreal `+` entries remove duplicates and would break paired endpoints. This was caught in the first PIE readback and corrected; the strengthened test checks all 156 endpoints.

Verification completed:

- Native editor build succeeded. A first cold-PCH build was canceled after no completed compile action; the standard accelerated build passed in 239.90 s. The strengthened test build passed in 214.63 s. The 2.5 GB PCH resides in a junction to D:; disk reads dominated both builds.
- `SeaplaneVR.Audio.Island` passed after a fresh editor restart, with zero errors/warnings. It checks imported mono/loop assets, complete shoreline configuration, actual Unreal distance attenuation, startup once across prime/crank, running/coasting/stopping, repeated ignition, invalid telemetry and component teardown.
- `SeaplaneVR.Physics.FlightComponent`, `SeaplaneVR.Journey.PresentationMath` and `SeaplaneVR.Smoke.ModuleLoad` passed with zero errors/warnings. This is focused regression coverage, not a complete project or headset test suite.
- Fresh MCP audit verified all six saved waves, durations, loop flags, source hashes and licenses.
- Production PIE logged `sources=6 shore_segments=78 tree_points=10763` and the real production aircraft. Waves, breeze and foliage components were playing; the bird had a scheduled position and varied pitch; both engine components remained silent at unpowered spawn.
- A 50.453-second, 48 kHz stereo recording of the actual master mix contained 4,816,104 nonzero samples, RMS −46.65 dBFS and peak 0.03955. It is retained at `gates/island-audio/Island_runtime.wav`. This demonstrates rendered audio at the initial beach location, not perceptual headset mix approval or a performed engine-start journey.
- Production map SHA256 remained `ba3c31abc8d39d70c0a9aad619997a83b1bd01ff9ae93a8a135a4c2ec8adb9b6` before import, after fresh load and after PIE. Dirty-map lists stayed empty. No map, Blueprint, tree or material was saved by this task.
- Owned editors 45808 and 42708 closed normally. The serial Unreal authoring slot was returned to the pine task. The controls task received the hashed audio bundle for its next build.

The first runtime audit helper exposed UE5.8 Python limitations (editor-world access during PIE, an unexported subsystem library, and protected subsystem properties). The helper now reads the unique existing world subsystem identity and its world-owned AudioComponents. Failed attempts are retained in the editor log; they caused no saved changes.

Headset listening balance remains a separate check. Visual launchers use `-NoSound` and cannot audition this addition. Raw receipts/build/editor logs remain in `gates/island-audio`; the final native test results and import/readback receipts are copied alongside this note.

Controls integration update: task `Test PSVR2 controls in game` reports all 11 handoff files copied and SHA-verified in its separate checkout, the exact config overlay merged, an editor build passing in 51.72 s, and all 14 combined tests passing (12 Journey, Audio.Island and rendered PromptLifecycle).

The controls task subsequently built and launched the combined package at `C:/Users/User/Desktop/seaplane-vr-playtest/tools/psvr2/.local/packages/controls-1/Windows`. Its startup log at `C:/Users/User/Desktop/seaplane-vr-playtest/logs/psvr2-controls/headset-run-1/game.log` confirms `ISLAND_AUDIO_READY sources=6 shore_segments=78 tree_points=10341 aircraft=BP_S21_JourneyFixture_C_0`. That package uses saved environment checkpoint `759d620d`, audio integration commit `3fc5ef86`, and controller/panel fixes `75764665`; credits are retained. The different tree-point count reflects its earlier saved environment. The headset was in standby, so perceptual sound levels and a performed boarding/flight journey remain unverified.

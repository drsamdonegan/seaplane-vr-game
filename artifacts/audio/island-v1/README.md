# Island audio — first ambient pass

The [September 8 engine-drone update](../../../docs/vr/PSVR2_ENGINE_AND_CONTROL_FEEL.md) replaces `SW_EngineRun` at runtime with continuous native synthesis driven by completed RPM/load telemetry. The original run recording and its provenance remain archived; startup and island ambience continue using the recordings below.

Six 48 kHz, 16-bit mono WAV files prepared for spatial playback in Unreal. All source recordings are CC0. These are edits of Freesound's publicly available HQ MP3 previews, not the lossless originals. The original page snapshots and preview bytes are retained in `source/`; `manifest.json` records URLs, hashes, processing and durations.

| Use | Recording and creator | Changes |
|---|---|---|
| Shallow surf | [Waves Lapping Shore — Tom_Kaszuba](https://freesound.org/people/Tom_Kaszuba/sounds/659002/) | 38-second crossfaded loop |
| Breeze | [Gentle wind — fthgurdy](https://freesound.org/people/fthgurdy/sounds/528944/) | 8.4-second crossfaded loop |
| Foliage | [Leaves Rustling — ericnorcross81](https://freesound.org/people/ericnorcross81/sounds/570759/) | 38-second crossfaded loop; gaps retain occasional rustle |
| Birds | [Bird Chirp — swiftoid](https://freesound.org/people/swiftoid/sounds/182507/) | Short one-shot with edge fades |
| Engine startup and running | [Airplane start propeller.wav — Zerono1](https://freesound.org/people/Zerono1/sounds/568127/) | Leading quiet trimmed; startup one-shot and separate stable running loop |

License: [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Creator credits are retained voluntarily. All edits are mono downmixes, resampled to 48 kHz, filtered below 70 Hz and level-adjusted with peak headroom. This is generic propeller audio, not an authentic S.21 engine recording. Bird species/location are not an ecological reconstruction.

Authoring: `scripts/game/audio/sources.json` and `prepare_audio.py`; shoreline/config generation: `configure_audio.py`; fixed Unreal MCP import and audit: `unreal_audio.py` through `SeaplaneBuilderTools.island_audio`.

Runtime settings are under `[/Script/SeaplaneVR.SeaplaneIslandAudioSubsystem]` in `DefaultGame.ini`. It enables only on `L_IslandJourney_V1`. Waves follow the closest segment of the accepted beach waterline, foliage follows the nearest actual tree crown, breeze fades outside the island, and bird calls play at nearby trees every 16–35 game seconds. Six managed audio components cap voice count. Engine audio reads completed physics mode/RPM and never writes controls or physics. Map actors, Blueprints and scene assets are unchanged.

Listening revision (7 September): wave gain is now 0.28 instead of 0.65 (−7.3 dB); breeze peak gain is 0.09 instead of 0.30 (−10.5 dB). Breeze uses rounded 6–10 second gusts, varied between 70–100% of that peak, separated by 18–35 seconds of silence. Its own random stream preserves bird timing, pitch and locations. Birds, leaves, engine audio and all six recording assets are unchanged. The selection preview above preserves the initial mix and does not represent this revision.

Do not use `-NoSound` for listening. Existing visual-capture launchers deliberately disable audio. The next playable build must include the new native source, configuration and `/Game/SeaplaneVR/Audio/Island_V1` assets. Packaged inclusion is configured explicitly with `DirectoriesToAlwaysCook`.

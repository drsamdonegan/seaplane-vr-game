# Local planar reflection pilot

Completed diagnostic from e601f392: rejected for live rendering cost. Use AUTHORING.md
and the final audit for the outcome. The broader NI-AAA goal remains active.
Serial Unreal MCP route: ART_ROCK_PATCH_WATER_PLANAR1_*.
The launch-only clip-plane override is in the retained control evidence; no project
renderer defaults or production map were edited. Saved water copies are trial assets.

Engine API pitfalls observed in this pilot:

- Use named Rotator arguments. This build's positional constructor interpreted the
  second argument as pitch, producing a tilted reflection. `planar-horizontal.json`
  proves the corrected up vector [0,0,1]. The earlier `abab50` run measures that invalid
  setup and MUST NOT be reported as the horizontal pilot's performance.
- Setting HiddenActors through set_editor_property was rejected as an edit on templates.
  The supported SceneCaptureComponent.hide_component function is used instead. The
  original scene stayed exact while the single partial actor was inspected and recovered.
- HiddenComponents is not exposed to the Python property reader. Do not repeat that read.
- Images captured immediately after crossing four kilometres can show differing texture
  residency. Hold the home camera before matched baseline/candidate comparisons.

All engine scene work is in native-pilot.py; perf.py owns bounded callbacks and restoration.
No frame-rate, full art, headset, flight, taxi or final-user-approval pass is implied.

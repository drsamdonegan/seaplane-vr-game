# Powerplant engineering preflight — 2026-09-06

The engine audit found two missing parts of realistic flight: shaft RPM/load state,
and the pitch moment caused by the elevated propeller. Native Unreal MCP observations
and an executed engineering worksheet now quantify the starting point. **No engine
behavior, C++ runtime or saved asset has been changed by this checkpoint.**

Current thrust responds immediately to the input switch and throttle, with a speed
falloff. It has no shaft-power budget or torque reaction and acts at the COM. The
propeller presenter reconstructs throttle from thrust and smooths a separate visual
RPM. The RPM instrument remains INOP; this proxy cannot satisfy engine simulation.

## Evidence and implications

Owned editor 11028 opened the production map through the guarded MCP launcher.
Serial discovery, tool descriptions and clean inspection preceded all reads.
The actual DataAsset reports 1,400 kg, density 1.225 kg/m³, maximum thrust 8,000 N,
falloff 0.5, reference speed 90 m/s, visual maximum 1,900 RPM and diameter 2.4 m.
The actual PropHub is (-0.95, 0, 1.95) m in the body frame; its disc has the same height.

The saved symmetric body box has zero COM nudge. Its disabled 100 kg mass-override
field is not live runtime mass evidence. The configured Chaos mass, COM and inertia
still need readback when the new model is implemented. The calculations below use
the design COM at the box origin and positive axial inflow.

| Forward speed | Current full thrust | Ideal minimum shaft power | Omitted thrust pitch moment |
|---|---|---|---|
| 0 m/s | 8,000 N | 214.929 kW | +15.600 kN·m |
| 50 m/s | 5,777.778 N | 340.062 kW | +11.267 kN·m |
| 90 m/s | 4,000 N | 375.383 kW | +7.800 kN·m |
| 120 m/s | 4,000 N | 491.743 kW | +7.800 kN·m |

The positive physical Y moment pitches the nose down in Unreal. These are calculated
loads, not observed rotations. The shaft-power values are ideal lower bounds before
real propeller losses, not a measured aircraft rating. The current thrust law stays
at 4,000 N above 90 m/s, so its required power grows without a finite ceiling.

The worksheet uses ideal actuator-disc momentum and wake-energy relations from
[NASA's propeller thrust explanation](https://www.grc.nasa.gov/WWW/K-12/BGP/propth.html).
The independent force-power and energy-flux calculations agree to a relative tolerance
of 1e-12; a separate static closed form agrees. The negative control rejects T·V as
total shaft power because it excludes wake energy, including all shaft power at rest.

![Power and moment requirements](raw/gates/p3-powerplant-design/calculation-3/powerplant-requirements.png)

These calculations constrain the next engine design; they do not replace it. The
[migration contract](../../vr/POWERPLANT_IMPLEMENTATION.md) requires versioned power,
torque, inertia and propeller data; solver-owned start/run/stop state; torque/load
integration, thrust station and reaction; explicit coast/reset semantics and live
propeller interlocks; completed RPM publication and an authored sixth needle; and
applicable mass/inertia, trim, water and flight revalidation. It references the
[JSBSim propeller model](https://jsbsim-team.github.io/jsbsim/classJSBSim_1_1FGPropeller.html)
for the torque/inertia and advance-ratio approach. No external model, source code or
coefficient table was imported, and no JSBSim comparison has been run.

## Recorded attempts and retained state

- The first generic hub query could not read `AttachParent`; the corrected second
  query reads supported properties. The existing fixed world audit independently
  verifies both complete saved maps and all 1,079 content packages.
- Final editor inspection is clean. The first closure guard rejected a timezone
  conversion through a culture-formatted string. Direct DateTime comparison proves
  identical native/receipt starts. Normal close is then ignored; only the verified
  owned clean editor is terminated. No native process remains.
- Worksheet 1 fails on an incorrect repository parent index. Worksheet 2 passes its
  equations, but image review finds an encoding error in the title. Worksheet 3 fixes
  that text, passes the same equations and produces the inspected plot above. All
  source versions and outputs are retained; no fourth worksheet run is needed.
- A host attempt to JSON-parse plain-text MCP discovery also failed. Some transient
  host errors are described retrospectively in `attempts.json`; retained native logs
  and raw tool outputs are distinguished from those descriptions.
- Current compiled proof `0ee62a664e1bb286aa46622db36e6644a592ad95172ed0e41e48b0ac952b9fb9`
  still validates. There was no C++ change, rebuild or repeated native gameplay test.
- Production remains `ff410933ff46e82279ddff1ed554f0033dd00a880684194b1fdbe0140ef64ceb`;
  the approach fixture remains `67342b71feaa9557113d0a28603160fb458f1e07ad24afbbf29a635be3b91a22`.
  Host content hashes after closure also verify all 1,079 packages unchanged.

The engineering script is
`unreal/SeaplaneVR/BuildScripts/Engineering/powerplant_preflight.py`. It takes the
retained MCP evidence, current bound source/assets and a fresh output directory;
its result explicitly sets runtime test, model implementation and acceptance flags
to false. It emits JSON, CSV and the standalone PNG.

The stateful engine implementation has not begun. Full gameplay, the AAA visual
target, current packaging and actual PSVR2 acceptance remain open. Parked taxi,
depth, water, foliage detail and startup/gangway scopes retain their caps.

The archive has 45 payloads totalling 20,471,874 bytes. `manifest.json` records their
hashes; `verify.py` checks disk and actual Git-index bytes and writes
`index-verification.json`. Source, compiled-proof records, failures and native
observations are retained; runtime binaries are represented by provenance hashes.

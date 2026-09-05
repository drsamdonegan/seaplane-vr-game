# Default-flat water facade source — 2026-09-05

The candidate adds a GT water facade, pure completed-step clock and a generated
WaveV1 material packet. Standalone C++ passes 48 clock/packet controls; standalone
DXC compiles the actual unpacker and generated Custom-node body. Source checks bind
GT-only copying, cm/SI conversion, exact MPC inventory, opt-in, completed-time use,
readback-before-publication and shader mapping. The UObject/module code has **not**
been compiled or run in Unreal. No caller activates this facade; no asset changed.

Default startup still creates UFlatWaterProvider. `-SeaplaneWaveV1` only permits
preparation; the flag does not activate waves. `UGeneratedWaterProvider` copies its
snapshot once on the game thread and refuses in-place reconfiguration. The existing
cm interface converts XY by /100 and output height/velocity by *100 exactly once.
`TrySampleSurfaceOnGameThread` returns failure without changing its output. Its
legacy interface has no success bit, so failed legacy calls return a NaN height
sentinel; callers must check validity. Physics must never call this UObject API.

`UWaterSurfaceSubsystem::BuildPhysicsSnapshot` copies a pure metre snapshot for the
prepared wave provider. For the existing flat provider it builds an exactly zero-
amplitude snapshot at that provider's sea level. An unsupported provider is refused;
it is not silently replaced with a flat snapshot. The frozen flight kernel is
unchanged: a later explicit pure SampleWater branch is still needed to consume it.

## Clock and activation sequence

The bridge supplied these source fields: BodyGeneration, Epoch, CallbackSequence,
SimulationTimeSeconds, DeltaSeconds, Faults and bPostIntegrateObserved. Body/epoch
zero is unarmed. The clock uses **SimulationTimeSeconds + DeltaSeconds** as the
completed boundary and requires the consumer to attest that the owning scene has
completed and this is its latest completed record. It rejects missing completion,
faults, identity mismatch, stale/duplicate sequences and overlapping/regressing
time. Skipped GT-consumed records are allowed at a newer completed boundary.

The value helper does not implement a Chaos fence. Scene completion, latest-output
freshness and retirement must come from the bridge/caller's actual lifecycle proof.
The pre-integration Kernel.RigidState is not a completed presentation pose.

1. Root authors `/Game/SeaplaneVR/Water/MPC_WaveV1.MPC_WaveV1` and the corresponding
   material/geometry through MCP using the generated contract below. Keep rendering
   gated until the first completed packet is available.
2. Before registering physics, call `PrepareWaveV1Run` on GT with the explicit run
   origin, expected body/epoch and validated source snapshot. It requires the exact
   versioned MPC and sets Ready=0. The existing flat provider remains active.
3. Call `BuildPhysicsSnapshot`, freeze the returned value for the solver registration,
   and arrange the pure flight-kernel water boundary. Do not retain a provider pointer
   or call the subsystem from a callback.
4. After the owning scene completes, copy the bridge's latest fault-free record into
   FCompletedPhysicsStep. Supply its callback sequence as the observed latest sequence;
   this must be established after draining the completed output channel. Call
   `PublishCompletedWaveStep` with a double world anchor. It validates the clock,
   rebases phases to the completed time, writes/readbacks the full packet, enqueues
   one deferred uniform-buffer update, then commits the GT clock/provider.
5. On pause/focus suspension, make no new publication; water holds the last completed
   time. Consumed solver dt carries dilation. Never substitute GT WorldTime, wall time
   or the material Time node. A publication failure must stop the diagnostic/run
   before further physics; it is not a warning that the caller may ignore.
6. For reset/shutdown, observe actual retirement first, then call `EndWaveV1Run(true)`.
   The argument is a required caller attestation, not a fence implementation. The
   method deactivates the packet, restores the prior flat sea level and clears state.
   Prepare the next explicit body/epoch/origin only after that. The currently audited
   bridge retirement limitation remains a blocker to claiming this sequence tested.

External SetProvider calls are refused while a wave run is prepared, preventing an
uncoordinated visual/provider swap against a frozen physics snapshot. Existing flat
and null-mode behavior is unchanged when no wave run is prepared. Generated-wave
null controls require their own coordinated retirement/snapshot transition later.

## Material and shader seam

`scripts/water/generate_wave_material_contract.py` reads the same authored wave
schema. It generates `WaveMPCV1.generated.h`, `WaveMPCV1.generated.ush` and
`scripts/water/wave_mpc_v1.generated.json`; the latter includes the complete asset
inventory and Custom-node inputs/code/outputs for root's MCP builder. The contract
has 34 named vectors plus Ready. It preserves exact schema words using 16-bit halves
in floats, packs all eight fixed slots and zeros inactive slots. Existing MPC_Water
assets and neutral parameter names are untouched.

Each packet's phases are rebased to completed physics time, so shader local time is
zero until the next coherent packet. Anchor high/low values support subtraction
before narrowing large world coordinates to float. Root must preserve that precision
in the material graph. The additional output WaveValid distinguishes inactive or
invalid parameter data from successful formula evaluation.

The facade requires `r.DeferUpdateRenderStates=1`; it does not change that cvar.
UE5.8.2's `Engine/Private/Materials/ParameterCollection.cpp:969` setters call
UpdateRenderState, which defers the buffer copy when that cvar is enabled. The
facade validates all names, writes Ready=0, sets/readbacks vectors, writes Ready=1,
then calls DeferredUpdateRenderState once. This establishes a complete **GT packet**;
actual render completion and CPU/GPU geometry parity still require a render fence
and the spec's readbacks. Failed packet writes deactivate Ready and require stopping.

The module adds an editor/cook-only `/SeaplaneVR` shader-directory mapping, guarded
against an existing conflicting path. It never resets global mappings. RenderCore
is an added private module dependency. Packaged games consume cooked shaders; cook,
shipping inclusion and default-module startup ordering remain untested in Unreal.

```powershell
python scripts/water/generate_wave_material_contract.py --check
python docs/audits/2026-09-05-water-facade/check_facade.py
```

After source integration, root must build the editor, run focused native GT/provider
and lifecycle tests, then create the material/mesh assets and perform formula and
production WPO/LOD/ring readbacks. No WaveV1 activation, flight, GPU correlation,
PSVR2 or visual acceptance is claimed by this source commit.

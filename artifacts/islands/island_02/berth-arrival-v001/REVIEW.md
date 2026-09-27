# AAA193 — close berth verified; departure geometry narrowed

The current softer cliff light and refreshed home environment remain in the selected
`new-island-velocity-1` playable build. This stage changes no art, assets, physics,
production configuration or package selection.

The actual desktop PIE journey reached the shortened jetty through normal home walking,
boarding, ramp and mooring operation, ordinary flight inputs, offshore landing and arch
taxi. Flight lasted **59.60594 completed-physics seconds airborne**. A stage-only pilot
copy changes the commanded lateral berth aim from -4.1 to -3.2 m to compensate for the
outward settling observed in AAA192; Y remains 225 m. Original dirty scripts are exact.

The ten-second close-berth check now **passes**: 43 samples over 10.716 seconds, each with
80 conservative component queries clear. Bounds on the true nearest float/fender gap
remain within **89.13–112.45 cm**, meeting the unchanged 50–200 cm criterion. The final
stationary aircraft is approximately island-local **[-4.0316,224.0707] m**, heading
46.7031 degrees, engine off. `route-summary.json` retains the complete summary.

## Departure remains open

A close-berth pass does not prove that the plane can turn back out. Read-only native
turn sweeps and 529 seabed rays show a steeply rising beach west/north of this stop.
Larger circular turns from the current position cannot be certified clear by the
conservative boxes. Box hits are not proof of exact hull contact or an impossible exit.

The first turn survey was flawed: it swept the six **world-anchored home gangway**
components with the aircraft. The C++ contract explicitly keeps these at home. That
source and all results are retained; surveys 2–5 use the 74 moving aircraft parts,
leaving the fixed home gangway in place. The valid berth check still correctly queries
all 80 components at their actual positions.

Progressive candidate surveys, guided by the observed contacts and seabed, found one
clear conservative 180-degree arc: a hypothetical body reference at **[-4.8316,218.0707]
m**, same heading/height, turning left with a **3 m radius**. All 2,664 swept component
queries clear, including 25 cm base margin and additional rotation/chord inflation.
This start is 6 m seaward and 0.8 m outward of the actual stop. **No aircraft was moved
to it.** The steering radius, actual arrival, float/fender separation there, continued
exit through the arch, and return flight are unverified. The static arc is not a played
turn or full attitude/wave proof. No jetty relocation or shoreline change is justified
by these conservative diagnostics alone.

Next: use the saved bathymetry and candidate to plan a new ordinary-input arrival near
the outer end. Account for the observed coast/heading response; do not blindly copy
the desired body position into the pilot aim. Confirm actual close-berth clearance and
achievable turning space, then taxi out and fly back. If tight steering is infeasible,
inspect a different arrival orientation/path with the full aircraft envelope before
changing accepted art. Do not repeat old construction or performance experiments.

## Evidence and limits

- 2,520 successful flight/taxi/arrival samples have finite, valid completed physics and
  ready controls. Entry, arrival and three captured motion frames were viewed.
- `actual-arch-taxi.mp4` contains 187 consecutive native cockpit frames at their recorded
  physics sample intervals, with no retouching, interpolation or camera repositioning.
  The planned 12-second capture **failed its 55-second wall deadline**, yielding only
  4.121 seconds of solver-time span. Raw frames remain in the D-backed stage; individual
  hashes and request poses/times are in `motion-manifest.json`. Request poses are not
  exact render-thread camera proof. Capture overhead is not performance evidence;
  three frame inspections do not establish exhaustive continuous visual acceptance.
- First departure attempt failed while still moored: the M key was initially sent
  before the ramp completed stowing, then refused with nonzero throttle. The finite
  pilot stopped normally. M was accepted after ramp/engine/throttle readback; the
  second flight passed. No guard was bypassed. Wait for STOWED and the mooring-change
  receipt before starting any future pilot.
- Fresh 625-actor world matches the delivered baseline before and after PIE, normalizing
  only transient pointer addresses. All 26 protected runtime/source paths and the
  external launcher selector remain byte-identical. Temporary dispatcher restored.
- Editor 4020 stopped PIE and logged normal shutdown; its process is absent. The OS
  waiter returned a **null exit code**, so OS exit 0 is not claimed. No native owner or
  recording callback remains. The stage helper is unregistered and guarded to closed
  PID 4020; rebind deliberately for a future owned editor.
- `native-evidence.zip` preserves all native receipts, logs and full survey rows with
  per-file hashes. The current package is unchanged. This is editor evidence, not
  packaged-input, manual, headset, performance or whole-AAA acceptance.

Full AAA quality, final user review, packaged route and target VR performance remain
active. The pending PR/LFS work is separate.

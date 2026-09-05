# Mooring and flat-mode integration candidate

Source preparation in B after the passing flight-component checkpoint1cdb36c. Compile/runtime validation is pending; no fixture, desktop journey or PSVR2 acceptance is claimed.

`MoorToggle` uses M on desktop and the canonical candidate controller action; engine QuickStart stays separate. The sole seated control owner may release the fixed dock constraint only with completed healthy physics, zero throttle, at most20cm/s and3deg/s, at most8 degrees tilt, an original reviewed berth, explicit reviewed stowed gangway and a reviewed clearance volume. A current Pawn overlap query and padded Explorer head check must find the volume empty. Both review flags default false; empty space does not substitute for stow proof. The volume must be authored at unit scale with its actual box extents.

Capture uses the original berth, with no teleport and no new berth: at most75cm position difference,8 degrees heading difference, engine stopped, and all shared guards. Constraint validity/broken state is read back. Release/capture requests a fresh neutral physics epoch. Boarding/exit remains forbidden without a live fixed fixture. Physical rope/cleat behavior, animated gangway stowing and full-body occupancy remain unimplemented; this is a fixed-fixture vertical slice.

The pure MooringPolicy test covers ownership, missing physics/berth/stow/occupancy proof, linear/angular/attitude limits, throttle, return distance/heading, engine state and nonfinite inputs. Existing seat-transform and analog-release identities must also be rerun with root's explicit flat source. A separate real-client ChaosJourney flight test is being prepared by the flight agent.

A related lifecycle guard now requires Configure after component unregister/reregister, preventing activation after the pre-TermBody hook was removed. Completed sleeping telemetry reads the pulled body state. These changes await the same focused build.

Root's input recipe022beab is integrated as94b862e. The only conflict resolution preserved B's builder baseline and inserted the17 journey entrypoint lines; unrelated lighting code was not imported. Input assets must still be created and freshly verified through Unreal MCP in the fully populated G project.

Cycle1 actual result: editor build PASS (PID37648,66.29s); focused native PID34800 exit0, all11 exact identities PASS with zero errors/warnings and unchanged source bindings. This only validates the development fixture policy. Root identified the stricter product requirement: actual bow MooringSocket within50cm; the75cm actor-centre candidate is NOT product acceptance and will be corrected before final integration.

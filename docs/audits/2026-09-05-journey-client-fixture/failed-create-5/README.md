# Third actual fixture creation: saved reload failure

Create5 in Unreal PID9360 assembled all six actors, passed the full in-memory scene checks and saved the map. After loading the saved map, the actor's serialized MooringSocketSource was None. The actual Hull mesh socket remains verified; the failing link is a raw pointer to a Blueprint-created component. The final notify-NEVER assignment fixed construction-time replacement but did not survive reload.

The manifest preserves the full saved map, data asset and raw failure/native readback evidence. These packages are retained for a read-only native binding repair; no fourth recreation is authorized by this sweep. Create2, create4 and create5 are the three actual scene-creation cycles; create1 and create3 failed before scene creation. ClientBoarding has not been run against this known-invalid fixture.

A canonical current-owned Hull resolver is being prepared with the existing socket, rigid transform and collision checks. This archive is a failure checkpoint, not a playable or visual pass.

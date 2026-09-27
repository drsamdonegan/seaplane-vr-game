# Rear accessory drive construction

25 September 2026. Native construction review completed for accessory02 through
official Blender MCP after the environment's explicit release. Source lives in
`scripts/aircraft/warbird/accessory.py`, `accessory.json` and `accessory_layout.py`.
This is the preserved standalone construction candidate. Later engine-integration02
installs it with the generator/oil pump and a rear support casing/keyed crank drive;
see REAR-JOINT-CONSTRUCTION.md. Final systems, finish and runtime integration remain
unfinished.

## Construction reference

[FAA Powerplant handbook, chapter 1, page 1-7](https://www.faa.gov/sites/faa.gov/files/03_amtp_ch1.pdf)
describes a cast rear accessory housing, removable mounting cover and geared drive
shafts. Its Figure 1-6 illustrates an opposed engine, so it is used only for the
separation of components, not the radial layout or dimensions. Page 1-7 was rendered
from the existing local PDF and visually inspected for this pass.

Local PDF SHA256:
`2feea07de5e5658386f74c8b284640b8c6115712eed664028c78fe3623a99314`.
Reference image: `artifacts/aircraft/warbird-v001/references/faa-ch1-accessory-07.png`.
All dimensions and this particular four-pad arrangement are original design estimates.

## Candidate assembly

The separate cast front housing and rear cover have actual bearing seats, a split
gasket, cover fasteners and receiving holes. A 72-tooth crank-driven gear drives two
32-tooth magneto gears and two 48-tooth takeoffs for the generator and oil pump.
All five gears, shafts, keys, bearing bushes, spacers, thrust washers and retaining
collars are separately addressable service objects. The output shafts have machined
tangs. Four removable transit covers protect the unfinished accessory connections.
Those covers do not represent completed magnetos, a generator or a pump.

Local Z points aft, local X port and local Y down when integrated into the engine.
External gear meshes reverse rotation. The magneto ratio is -2.25 relative to the
local input shaft; generator and pump drives are -1.5. Mapping the engine's forward
axis to this rear-facing coordinate frame changes the input sign. Final rotor and
distributor firing phase still requires an integrated native review.

The proposed origin at engine X=-0.300 m reserves space ahead for the induction
section. Its flange holes and central input sleeve are explicitly marked as pending
external connections. The induction chamber, starter, matching crank connection,
actual accessory couplings, oil galleries, seals and complete installation remain
unfinished. Do not present this candidate as a complete operating engine.

## Executed evidence and native queue

`accessory-layout-offline.json` checks signed gear ratios, radial gear envelopes,
separation of nonmeshing gears, mounting-flange space, wall thickness, bolt-hole edge
margins, bearing seats and axial gear room. These checks pass. Python syntax checks
also pass. Neither proves Boolean topology, actual tooth contact or appearance.

Accessory01 generated 111 separate parts and 276,544 evaluated triangles. Its
generic solid/ID/dependency/assembled-pose audit and all 40 selected evaluated
surface pairs passed. Image review found an overbright studio and a clipped transit
cover in the exploded view. Accessory02 lowers the studio lighting and widens/recentres
that view. All three fresh images were visually inspected; the split casting,
exposed gear train and lifted cover assembly are legible. This does not certify a
full removal sweep or finished wear/material quality.

The assembled source was saved and reopened; generic audit and all 40 surface pairs
passed again. Source:
`artifacts/aircraft/warbird-v001/accessory-review-02/Warbird-accessory.blend`.
SHA256: `56047b9d10dccb6f078b1835e2f6d70919978c8759d5501b1b546dab923e897a`.
Reports and the three images are in the same directory. Earlier sources remain intact.

Next: build the induction section and accessory connections, then integrate with
reviewed engine03, magneto02 and the generator in a fresh engine candidate. Do not
overwrite the delivered repair prototype or claim the old engine already contains
these additions. Dynamic tooth contact, complete service access and external
connections still require integrated native review.

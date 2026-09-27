# Oil-pump construction

25 September 2026. Original pressure/scavenge oil-pump source in
`scripts/aircraft/warbird/oil_pump.py`, `oil_pump.json` and `oil_pump_layout.py`.
`oil_pump_installation.py` mounts it on a fresh accessory-case candidate, preserving
the earlier reviewed sources and the playable repair prototype.

## Reference and scope

[FAA Powerplant handbook chapter 6](https://www.faa.gov/sites/faa.gov/files/08_amtp_ch6.pdf),
printed pages 6-6 through 6-8, informed the gear chambers, relief path and service
parts. Figure 6-6 was rendered and visually inspected. Figure 6-32 (page 6-22) was
also inspected for the tandem pressure/scavenge arrangement; it appears in the
turbine section and is used only for component relationships. It is not evidence
for the dimensions or a specific WWII pump. Pages 6-22/23 were read as well.

Local PDF: `artifacts/aircraft/warbird-v001/references/faa-powerplant-ch6.pdf`.
SHA256: `75f275d7ce07032eb3cd154c4406d71140b2d0ffc82b52319cfac05f4a96e8de`.
Reference images: `faa-oil-pump-06.png`, `faa-oil-pump-22.png`; extracted text:
`oil-pump-reference-text.txt`. All dimensions and the casting shape are original
design estimates. No oil-flow, pressure, strength or manufacturing certification.

## Separate construction

- Integral mounting flange/drive-end bearing plate; two bored chamber castings;
  ground interstage separator and removable rear cover.
- Two pairs of 16-tooth gears, module 2.5 mm. Pressure stage width 18.6 mm;
  scavenge stage width 30.6 mm. Nominal end clearance is 0.1 mm per face.
- Ground drive shaft, stationary idler spindle, separate keys, three drive bearing
  bushes, two idler bushes, seal cartridge, thrust washers and actual circlip grooves.
- Four open oil-line unions with separate copper sealing washers and matching
  radial bores. A cored relief-return passage wraps around the gear cavities.
- Removable relief plug, copper washer, spring, thrust cup, steel ball and seat.
- Four split gaskets, eight cover bolts and washers. Mounted variant adds four
  flange bolts and washers; the gearbox's existing flange gasket remains separate.

The pump can detach as a complete assembly after the four flange fasteners. The
source assembly records that operation separately from the detailed piece-by-piece
teardown graph. Actual game interactions for this pump are not implemented yet.

## Review findings

Pump01 generated 58 individual service parts. Generic solid/identity/dependency/
assembled-pose audit passed. Surface review found the spring's wire extending into
both end seats. Pump02 moves the spring centreline ends inward to accommodate the
wire radius. Four washer/casting BVH overlaps were intentional coplanar contacts;
evaluated half-space tests verify zero gap and no penetration instead of floating
the washers away from their seats. Pump02 passed 50 selected surface pairs and all
four mating-plane checks.

The first exploded view clipped its upper cover. Pump03 widens and recentres the
view and adds an isolated relief-valve teardown view. The integrated dimensional
check also found that the coupling entry would overlap the gearbox shaft's round
shoulder. Its front edge was shortened 1.9 mm, leaving 0.3 mm nominal clearance
beyond the start of the milled tang. The opposite pump-shaft shoulder retains its
0.3 mm clearance. Native installation01 confirmed shaft/coupling separation and
zero flange-gasket gap, but found all four mounting bolts crossing the neck taper.
Pump04 gives the bolt circle a flat seating ring, and the analytic review now checks
both radial seat margins. The relief-ball normals were smoothed after its close-up
exposed faceted highlights. Native installation02 passes these corrections.

## Saved and reopened checkpoint

Pump04: 58 separate parts, 158,594 evaluated triangles. Solid, identity, removal-
graph and assembled-pose audit PASS; 50 selected surface pairs and four washer
mating-plane checks PASS. Assembled, internals, exploded and relief teardown views
were visually inspected. Source: `oil-pump-review-04/Warbird-oil-pump.blend`.
SHA256: `b513955b113662c65481f1853f679c4ed6886790dd697966240babf04a6eddfe`.

Installation02: 168 separate parts, 432,564 evaluated triangles. Reopened solid
audit, 40 accessory pairs, 50 pump pairs, four washer contacts and 207 mounting
pairs PASS. Flange/gasket gap is zero; shaft-end separation is 7.4 mm. Installed
and detached views were visually inspected. Source:
`oil-pump-installation-02/Warbird-accessory-oil-pump.blend`.
SHA256: `606d885a84bab8e8892b9ca92f47668435c846eb80ce82e8dd94877d791ca581`.

Sources and evidence are under `artifacts/aircraft/warbird-v001`; the final receipt
is `oil-pump-native-review.json`. Blender8428 was closed after the reopened checks.
No Unreal assets or playable packages changed in this source batch.

## Remaining work

Oil tank, sump pickups, filter, cooler, hoses and engine galleries remain unbuilt or
unconnected. Spring rate, relief pressure, pumping flow and dynamic tooth contact
are not simulated. Thread flanks, final cast/worn finishes, UVs and full service
removal sweeps remain unfinished. Static selected-pair results are construction
evidence, not a complete operating oil system or full-aircraft acceptance.

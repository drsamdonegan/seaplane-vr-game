# Brushed generator construction

25 September 2026. Generator02 has been generated, visually reviewed, saved and
reopened through official Blender MCP. `generator.py`, `generator.json` and
`generator_layout.py` provide this original four-pole brushed DC construction
candidate. Complete electrical installation and final finish remain unfinished.

## Reference and interpretation

[FAA AC 65-9A, printed pages 390–394](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_65-9A.pdf)
describes the field yoke, poles, insulated coils, slotted drum armature, segmented
commutator and sliding carbon brushes. Figure 9-9 on printed page391/PDF page397
was rendered and visually inspected. Text on PDF pages396–400 was read. The figure
informs the service-part layout; dimensions and this particular model are original
estimates. No named generator replica or rated output is claimed.

Local PDF SHA256:
`f9eaae5ef3d38f23fe1dbd885e17e97704411c9938cecfa8a1cab574a38da38b`.
Saved source/reference: `artifacts/aircraft/warbird-v001/references/faa-ac65-9a.pdf`,
`faa-generator-397.png` and `generator-construction-text.txt`.

## Authored construction

- Separate magnetic yoke, drive-end flange, windowed commutator-end frame and
  removable brush inspection band with clamp ears and screw.
- Ground shaft, separate parallel key, slotted drum core, open-ended U-shaped slot
  liners, fibre wedges and24continuous two-turn lap coils with rear return paths.
- Four independently removable field-pole stacks, insulating formers, wound packs,
  outer wrap and their actual radial mounting screws/receiving holes.
- Twenty-four copper commutator sectors, mica separators/sleeve/end rings, steel
  hub and retaining collar. Adjacent coils reach distinct solder positions on the
  same sector; no wires end on mica separators.
- Four shaped carbon brushes with guides, side mounting lugs, insulated supports,
  pressure springs and copper pigtails. Both shaft bearings remain service cartridges.
- Separate double-tang coupling with two blind sockets. The input and generator
  shafts have a 7mm axial gap; the intervening steel web transfers torque. This
  corrected an overlap in the initial source layout. The standalone shaft/coupling
  surface pair passes. Later integrated mounting is reviewed in
  GENERATOR-INSTALLATION.md; the preserved standalone02 source remains unchanged.

The initial one-conductor routes were replaced with continuous two-turn coils.
Successive turns separate both radially and axially; coated sides and copper end
faces have distinct materials. Electrical sizing, production winding fill/bindings,
complete field/brush/output wiring, cooling duct and aircraft regulator remain
unfinished. The reviewed end turns are deliberately sparse construction routes;
they are not a finished production winding. Do not call the generator complete.

## Evidence and next action

Syntax checks pass. `generator-layout-offline.json` passes mounting-pattern,
rotor/brush/bearing spacing and drive-coupling envelope checks. The first route
check found coincident adjacent coil lead ends. Distinct solder positions corrected
that initial issue. The two-turn revision then exposed a self-intersection and
an adjacent-coil intersection. Radial separation corrected both. The retained
03/04/05 reports record that iteration; current06passes all23 relative coil offsets
and2926nonadjacent segment pairs within one repeated coil. At the current coated
wire radius, minimum pair gap is0.103mm and self gap0.271mm. These are conservative
centreline envelopes, not native slot/surface/appearance acceptance. The same route
function supplies Blender's geometry points. Liners now have open ends so they do
not put insulation walls through the coil exits. Service dependencies include both
coils occupying each slot and both wedges retaining each coil.

Following the explicit native handoff, generator01 built 188 separate parts and
154,768 evaluated triangles. Generic solid/identity/dependency/pose audit passed.
Of 439 selected surface pairs, one found a real defect: the coupling's rear edge
extended 0.2 mm beyond the shaft's machined flats and crossed its round shoulder.
Generator02 shortens that edge by 0.5 mm, leaving 0.3 mm nominal shoulder clearance.
An additional analytic shoulder check now catches the original layout error.
Current layout07 and winding-route07 pass; all 439 native surface pairs pass.

Fresh assembled, internals and armature images were visually inspected. They show
the removable inspection band, separate field packs, brushes, segmented commutator
and open-ended winding routes. Pigtails still end before the unfinished output bus;
this is an explicit installation gap. No full containment or service sweep is claimed.

The assembled source was saved and reopened; generic audit and all 439 selected
surface pairs passed again. Source:
`artifacts/aircraft/warbird-v001/generator-review-02/Warbird-generator.blend`.
SHA256: `4ea0f5907677f0d81c982e6f2a38ad087f562716896de1c291929e8a6cfdf14d`.
Native requests/results, reports and three images are retained beside the source.

The later generator-installation01 source mounts the generator beside the oil pump,
with a wider flange/bolt pattern and corrected gearbox-side coupling entry. Its
sampled axial service checks are documented in GENERATOR-INSTALLATION.md.
Next: complete the electrical/cooling connections and whole-engine placement. Preserve reviewed
engine03/magneto02, accessory02 and the delivered repair prototype.

# Shorter, rickety barrel jetty — AAA54 with AAA53 materials

Implemented the user's NI-D10 request: the jetty reaches roughly half as far from shore,
with genuinely cut and tilted plank geometry. The nominal span is37m→18.5m. Full-size
barrels remain; their count drops24→12. The fixed beach hinge remains in place.

![Packaged jetty](runtime-rickety-jetty-review-1-jetty_shore.png)

The82boards have staggered ends, edge splits, chipped silhouettes, independent shear and
small height differences. Source centreline samples across a90cm corridor found gaps no
larger than6cm; these are source surface measurements, not a played walking test.

Saved/reopened Blender source: `DriftwoodCove_RicketyJetty02.blend`, SHA6cdd6166cd707cb97e63b621221bd9574bbafdbfdab4eb1d8602fd7ef897f8e8.
Two native imports total30,736triangles, exact source positions/UVs, maxnormal delta.307°.
64static collision rays maxerror.0000276cm; near-shore barrel clearance163.8cm.
Actual PIE13.0056s/64samples:4.99794cm floating range, water valid, shore endpoints and
64contacts/sample synchronized. Fresh editor13644 reproduced the saved state.
264protected files and31unrelated/combat files remain exact. All other592actors unchanged.

AAA53 added scanned wood roughness and chipped/rusted barrel surfaces. Rusty Metal02 by
Rob Tuytel is CC0: https://polyhaven.com/a/rusty_metal_02 and https://polyhaven.com/license.
Surface01 barrels were rejected for excessive orange corrosion; Surface02 for a horizontal
normal-basis band; Surface03 retains the original paint palette and fixes that basis.
Geometry uses the accepted smooth barrel/rope normals. AAA53 had no separate package;
its retained materials ship in this combined build. See jetty-surface-v001/AUTHORING.md.

Both launchers now select D:/SeaplaneVR-Builds/new-island-rickety-jetty-2/archive/Windows.
Package SHAfc6357eadb67baf8082f660ac3de1e8b1cf886fd4ef69d0099a2d95a6b40a998; full current source/cook/archive and player/aircraft/
gangway/rival startup verified. Three actual packaged views inspected;600frames/view:
jetty_overview 5.0903 ms; jetty_deck 4.7422 ms; jetty_shore 9.5161 ms. These are1600x900mono timings, not stereo or90Hz acceptance.

Native deck/shore/fresh shore and3of36moving frames were viewed. PriorAAA53 images and
rejected attempts retained. Evidence manifest lists554raw files and
29actually viewed images with hashes. Overview1's queued shot
was superseded before writing and is not claimed. Package1 failed at pre-launch shell setup;
package2 succeeded using PowerShell7. See AUTHORING for all operational retries.

No actual character walk, seaplane arrival/berth or headset run is claimed here.
NI-AAA remains active; camp cloth, integrated water/vegetation/shore and user review remain.

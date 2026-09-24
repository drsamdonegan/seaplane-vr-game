# AAA145 shoreline delivery

The already-reviewed H144 candidate is now saved and packaged. The exact625actor
world matches H144 after apply, save/reopen and a separate fresh editor load.
The active source is ShoreGrade01 bbca346d; active terrain is ShoreDistance_V1Trial
with3045530/1522764/761382triangles. Depth450 Beach/Volume instances and the matched
water atlas are assigned;392stone Z adjustments are retained. The18canopy groups,
home island, aircraft/controls, short rickety jetty, outer rocks and flowing cliff
caustics remain unchanged. No C++ or Blueprint graph edits were made.

The original map is JourneyBeforeShoreRelease.umap.rollback (d4d8b1da). New map
cae475a6 has24selected packages and unchanged BuiltData. The full source/cook/archive
audit passed;653direct/graph/collision/render dependencies are cooked. Both public
selectors use new-island-shore-release-2. Canopy-distance-1 remains available.

Seven packaged1600x900mono views were opened. The shelf colour is softer while the
deep lagoon remains blue/teal and shallow stones remain visible. This is not removal
of every underwater contour: the bank shoulder is still visible. The separate old
arch-support edge NI-V56-BED-01 is also visible. These limits remain explicit.
The packaged motion pass retained16frames;000/040/080/120 were opened. Reflections
and cliff-light patterns change across them, with coherent bank shape and jetty.
600CSVframes confirm120actual camera poses within0.01047cm of requested positions.
Middle motion screenshots retain small CsvProfiler text. This is sampled camera
motion, not continuous footage acceptance or a flown/boarded/headset journey.

Typical fixed-view GPU times remain close to previous matching separate runs;
see package-timing-comparison.json. A119.6247ms GPU/144.1361ms frame spike in the
waterline capture remains unexplained. No frame-pacing or VR90Hz pass is claimed.
Normal packaged startup includes one explorer, independent aircraft, lowered ramp
and24part airborne rival. Combat gameplay was not retested in this environment pass.

The first wrapper invocation used Windows PowerShell5 and stopped before any build
at IsPathFullyQualified. Its failure receipt is retained; the fresh run2 usedpwsh7.
Native build succeeded with0errors and6warnings: headless XR, MCP notice and4slow
cache reads. Both native editors and both runtime captures exited. All19unrelated
and31external files remain exact; both intended launcher changes are recorded.

NI-AAA remains active. The user's final visual review, genuine played arrival/berth
and stereo performance are still open. Continue from current evidence; do not repeat
completed shoreline generation/qualification or the unchanged suspended PIE loop.

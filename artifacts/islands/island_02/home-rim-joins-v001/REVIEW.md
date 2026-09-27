# H215 — continuous shading at the home outer rim

NI-D15 owns scope: both islands environment art; no flight tests.

Fresh waterline, coast, rim and overhead views exposed a jagged interface between
the older wooded plateau and the finer H200 coast. Component visibility diagnostics
showed that the 536 matching edge vertices form a shared perimeter; shading breaks
made the boundary resemble separate overlapping sheets. Visibility was restored.

The source revision gives both sides a common world-space normal at those points.
Original native normals are retained elsewhere before export quantization. Geometry,
topology, materials and plant transforms stay intact. The two production render
bindings change; existing query/physical bindings retain their original meshes.

`HomeRimContinuous02.blend`, the two `*-final-source.npz` arrays and
`export-final.py` own the final source/export recipe. `HomeRimContinuous01.blend`
is the earlier preview. That trial changed shading away from the seam and exposed
a singular smooth-normal fan at Plateau vertex 40770. It was rejected and its
unsaved native assets were removed after restoring the map. The final export
separates that fan's normal encoding without changing vertices or faces.

Explicit FBX corner-normal checks pass. Native LOD0 positions differ from original
by at most 0.004102 cm (float conversion), with matching triangle counts/centroids.
All536 shared normal controls match through the native eight-bit tangent encoding
to vector error0.01012; final source normal error is below0.00786. The earlier
0.002-vector test assumed higher precision than the native encoding provides;
the corrected0.015 tolerance covers quantization, not the rejected1.27 error.

Six final native views and four views after save/reopen show a smoother connection.
Rounded upper rock forms and thin dark creases still remain: this shading repair
is not a completed coast sculpt or whole AAA acceptance. The home lagoon and both
islands' overall compositions remain intact. Compact beach/water angular edges
are still visible. `visual-review.json` records the personally inspected views.

Two new render assets have five distance levels each. The saved/reopened world
comparison verifies those two mesh bindings as the only scene changes among 677
actors. Existing query and physical bindings retain their original assets. All
92 original assets and materials are unchanged. Blender and editor owners have
closed cleanly; the temporary native dispatcher is restored. The MCP close
connection ended after the editor wrote its saved-close receipt and exited zero.

Build home-rim-joins-1 passed, including finalized staged/archive integrity.
Six actual packaged scenery views were personally inspected; the repaired coast,
home lagoon and compact island match the saved native scene. The same remaining
upper-coast and beach/water defects are recorded in NEXT-ART. The game capture
exited zero; both launchers select the reviewed archive. Closure audit verifies
source, map, new assets,92original assets,19unrelated files, restored dispatcher
and both selectors. No flight tests were run. Whole NI-AAA remains incomplete.

A completed historical build gate was moved byte-for-byte to D to make room for
the package. Its original path is a junction and every file hash agrees; no
historical content was deleted.

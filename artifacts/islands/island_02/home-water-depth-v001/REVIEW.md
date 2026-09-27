# Home offshore depth transition

The visible improvement is a continuous turquoise-to-blue transition at the home
entrance. The dark angular patch on the right of `before-home_arcs.png` is gone in
`persisted-home_arcs.png`. This comes from joining the actual submerged surfaces.

The previous entrance repair matched its terminal edge, while the widened entrance
still overlapped the adjoining shelf along both sides. H212 moves the X-only taper
into the offshore band from world Y=60m to 75m. Beyond 75m, 126 boundary edges and
127 points coincide with actual shelf boundary edges to within 1e-5m. Heights,
topology, UVs and the inner channel at world Y<=60m stay unchanged. The maximum
horizontal movement is 14m; 3140 vertices change at depths of at least 1.424m.
OuterShelf and DeepSeabed are unchanged. Render, query and physical geometry agree.

The diagnostic atlas is not delivered. It was baked from the pre-repair five beds
and did not fix the visible defect. Its PNG and manifest are investigation evidence,
not current production inputs. Temporary water/bed materials and the native texture
were discarded through Unreal MCP, and the original map was reloaded before the
geometry pass. The original production water graph, waves, material and atlas remain
exact. No flight tests or aircraft inputs were performed.

Blender source was saved and reopened. Native assets and map were saved and reopened.
Four render distance levels retain 16463, 9054, 4115 and 1647 triangles. 384 static
contact checks passed with maximum error 0.003059cm. Ten final-stage native views
were visually inspected, including the home aerial, entry, waterline and compact
beach; see visual-review.json. Six actual packaged scenery images have now been inspected; the offshore polygon
remains absent and both islands retain their established scenery. Delivery.json owns
the verified launcher selection.

The first texture preparation failed after importing the texture; its exact exception
was not exposed by the tool. Inspection found the exact three partially created assets
with the correct settled settings and size;
finishing compilation recovered them without duplicating the preparation. All these
diagnostic assets were subsequently discarded. Editor shutdown returned a transport
ReadError after the native close receipt; editor-exit.json confirms exit code 0.

This is an environment refinement, not whole-goal approval. Pale angular tree-root
skirts and some inner-channel underwater edges remain in the art queue.

# Larger island: wooded terrain pass

This revision gives the eastern woodland an asymmetric rise behind the existing
limestone crest. The first, taller proposal looked like a steep artificial mound;
the final landform uses 55% of that lift. The terrain peak is 72.74 metres, with a
maximum local lift of 20.66 metres. The coast, terrain boundaries and ground below
the accepted eastern rock crest remain unchanged.

The woodland follows the new ground: 459 large trees, 108 smaller plants and three
existing glade rocks move vertically. Tree rotations, sizes and instance identities
are preserved. The existing tree-base material fits 329 affected instances more
closely to the slopes; no new foliage material is introduced.

`HomeWoodedRelief03.blend` is the saved source. Its terrain geometry is unchanged
from revision 02, while its embedded dressing recipe records the final root and
rock adjustments. `source-manifest.json`, `dressing-final.json` and
`saved-manifest.json` identify the exact delivered source, assets and map.

The local improvement has been reviewed in seven Unreal views and three views
after saving and reopening. The terrain import matches all 338,069 oriented source
triangles exactly, with unchanged UVs. Five distance-detail levels are retained.
Static collision checks cover the altered ground and every affected tree base.
These are scenery checks; no flight tests were run.

This does not complete the AAA environment goal. The larger island still needs
more varied cliff shoulders and a less uniform outer silhouette. Exposed earth
between inland trees would benefit from restrained limestone and understory
composition. Keep the small island's accepted lagoon, arch, beach and water as the
visual benchmark. Do not return to oversized rock props or broad forest clearings.

See `visual-review.json` for reviewed image hashes and the current delivery state.

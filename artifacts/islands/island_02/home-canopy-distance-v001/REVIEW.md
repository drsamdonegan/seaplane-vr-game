# Home woodland at a distance

The home island's trees previously stopped rendering around 2.2 km away, leaving a bare brown skyline in offshore views. This pass adds a far crown level derived from the same eighteen authored tree variants. The existing 3,770 placements, close geometry, middle geometry and original material slots remain unchanged.

Each crown uses six cutout views rendered from the existing tree in Blender, arranged in a 2048 × 1024 atlas. The far mesh has twelve triangles; the middle model has 8,116. It enters at screen size 0.008 with a dithered transition and fades out between 7.5 and 8 km. This is asset complexity information, not a measured frame-rate claim.

The first material attempt failed to compile because PreSkinnedPosition was used directly in the pixel stage. The corrected graph passes its crown-normal calculation through a VertexInterpolator using the native VS and PS pins. All eighteen materials now compile without reported errors. No global culling settings were changed.

Actual before/after offshore views show a continuous green wooded silhouette at transition and distant viewpoints. Close aerial, woodland and lagoon views retain the detailed leaves and branches. This is a bounded foliage improvement; shoreline planting transitions, cliff joins and upper landform refinement remain part of the larger AAA art goal.

Source, import, save and delivery receipts are stored alongside this review. Six actual packaged scenery views were reviewed, the package passed integrity checks, and both launchers select home-canopy-distance-1. All native owners are closed and unrelated work is preserved. No flight tests were run.

The cook contains all 54 runtime canopy assets: eighteen combined tree meshes, eighteen crown materials and eighteen atlases. Eighteen imported source proxies remain editor authoring inputs; their geometry is embedded in the combined meshes' LOD2 and they have no runtime references. The initial verification incorrectly required these unused source meshes to cook; its explicit runtime list was corrected accordingly.

Packaged findings:

- The packaged home_distant and home_transition views retain a green irregular canopy above the pale outer cliffs, correcting the previously bare offshore skyline.
- The home_midrange view keeps a dense wooded silhouette with pale rock openings and a turquoise coast; no obvious rectangular crown cards are visible at these captured distances.
- The close home_glade view retains individual green leaves, exposed branches, varied tree heights and shaded ground. Near and middle render buffers were also checked against the originals.
- The small_aerial view retains the compact limestone enclosure, wooded rim, arch and turquoise lagoon. The larger island in its background now visibly has a green wooded top.
- The small_beach view retains pale sand, pebbles, clear shallows, tent and barrel jetty with layered limestone. This pass does not change those assets.
- These six still views verify this distant-canopy delivery, not full AAA completion, moving LOD behaviour or frame-rate qualification. Home shoreline planting, smooth cliff joins and upper landform refinement remain queued. No flight tests were run.

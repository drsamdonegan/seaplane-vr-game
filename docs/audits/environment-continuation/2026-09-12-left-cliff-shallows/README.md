# Left cliff profiles and shallow-water colour

The connected left cliff now has a continuous face in place of the large, regularly stacked outcrops. Source67/native40 replaces four render surfaces and their existing collision roles, with a separate full outer collider retaining the five submerged sectors. Tree roots move with their supporting surfaces. Smaller lips, smooth patches and the dark basal undercut still need polish.

ShallowOptics_V1 gives the nearshore water a brighter teal colour and slightly longer transmission. The initial 18 m deep-colour transition made the existing shelf boundary conspicuous; the selected 3–10 m transition reduces that edge. The existing thin froth, ripple/refraction graph, caustics and 995 submerged rocks, grass and coral remain in the scene.

Actual Unreal review covered six paired cliff views, eight before/initial/refined water views, three of 22 sparse cliff-motion frames and four of 53 sparse water-motion frames. These are mono editor samples, not continuous or stereo footage. Fresh loading verified the saved scene and zero unbuilt interactions.

All 1,367,406 imported triangles across four render meshes and the full collider match source position, winding, UV and corner normals within native precision. 3,776 isolated collision rays, 292 tree ground contacts and four isolated route sweeps per part passed. No C++ or controls changes.

The cliff adds about 1.47–1.57 ms in the broad mono view; two close pairs add 0.61–0.80 ms and one slow baseline outlier is retained. Candidate totals were about 28.4–28.6 ms broad and 27.1–27.3 ms close. This cost is an unresolved optimization item. The optical material showed no consistent cost increase across six balanced pairs. No headset frame-time or memory acceptance is claimed; physical PSVR2 testing is user-reported complete.

The full AAA goal remains open. Remaining work includes finer cliff naturalism, the basal join, foliage quality, water shadow/contact shapes and rendering cost. The evidence archive includes source67, native readbacks, preserved failed source attempts, comparisons, motion samples, timing CSVs, exact native assets and scripts. Earlier source62–66/native39 rejection is preserved separately in the adjacent left-cliff-profile audit.

Combined saved map SHA-256: `ddc75c67b78d29e71bc12844a0d04c15ab49dc27e314f23cbe1361d698af7bbb`. Combined package left-cliff-shallows1-1 from eef7ee3c built successfully in 224.95 s. Strict post-startup source/cook/archive checks passed: 51 files / 2,513,792,466 bytes / 1,589 cooked package headers. Startup21640 exited0 with one explorer, one aircraft, seven switches and three handles; actual diagnostic PNG inspected. Controls executable unchanged. Both main and playtest launchers select D:/SeaplaneVR-Builds/left-cliff-shallows1-1/archive/Windows and DryRun passed. This is mono diagnostic startup evidence, not a played journey or headset-performance measurement.

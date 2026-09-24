# Upper entrance cliff refinement - 2026-09-11

Source43/native28 reduces the oversized repeated upper shelves on both entrance masses. Wider transitions and a smooth displacement limit avoid the jagged lower edge seen in rejected source41. This is an intermediate improvement: remaining ledges, crowns, material repetition, vegetation, water and rendering performance still fail the full environment goal.

Source39 was rejected in source review. Source40/41 reached native27 but was rejected after five Unreal views; the mesh was archived, the saved map restored, and the unreferenced trial purged through Unreal MCP. Its first baseline capture overlapped the unbound import; baseline2 was captured after import settled and is the primary comparison. Source42 widens the boundary band from3.5m to8m, vertical fades from2m to5m, and smoothly limits radial displacement to8m (observed maximum6.9743m). Source43 transfers boundary normals without changing geometry or UVs.

Current map:521actors/1563packages. Renderer360 replaces223/255; existing traversal and aircraft collision roles156/190 use the same mesh. MaterialV9, compact0.7XY placement, full-size aircraft and controls remain unchanged under full-world comparison. Map SHA256:33eb4d8d65eeb8e574b6f5c5477ad3003b50f6e430598384af1b2e0cb9adfb18.

Source43:86769vertices,171925triangles,1613boundary vertices,2UVchannels. Blender SHA256:44fa76477f6e996cbb40ddfdb9299ac2e621bb2782648a0452f3f3019eb6b62c. FBX SHA256:103b1b42085fc9250703b2cdf3b390ba4559fac1bd40a81e27932cb1e2686dd6. Accepted .blend, FBX, source.npz and manifests are separately tracked under artifacts/environment/continuation/cliff-mass-v43; earlier sources and review evidence are archived here.

Native checks pass for every source/render triangle, winding, position, normal and UV. Fresh editor19912 reproduces identical compressed source/render buffers, carrying the complete initial verification into the fresh load. Both collision roles match793 independent FBX rays each (1586rays/244hits); four isolated route sweeps clear. Zero unbuilt lighting interactions. Five candidate stills, three fresh stills and motion samples000/006/012/018/021 from22 sparse mono editor frames were inspected. These are not a played journey, continuous video, stereo or headset performance evidence.

One six-stage balanced cost campaign per view completed/restored. Beach candidate medians18.00/19.15/18.55ms, deltas-0.339/+1.729/-2.051ms. Close medians32.90/31.17/32.57ms, deltas+4.007/-1.836/+2.874ms. Incremental cost inconclusive; close rendering expensive. cost_verified records reviewed measurements, not a budget pass, negligible cost or speedup.

Both launchers still use cliff-waterline35-1 at this checkpoint; accumulated38+43 needs combined packaging. Physical PSVR2 testing is user-reported complete and is not repeated as a cliff prerequisite.

New source/audit/capture roots are workspace junctions to D:/SeaplaneVR-Authoring. Large readbacks are on D:/SeaplaneVR-Review/native-readbacks. No existing files were moved/deleted for storage. Earlier automatic-review cleanup rejections remain in force.

The ZIP deduplicates payloads by SHA256. index.json maps original evidence paths to members; archive.json records its verified hash/size. External readback paths are explicit; raw failures retained.

## Current combined package

Build cliff-entrance43-1 from59486a2b completed successfully (BuildCookRun191.93s, native exit0). Strict source/cook/staged/archive checks pass before and after packaged startup22544, exit0. The actual packaged debug-camera image was inspected; log reports one possessed explorer, one independent aircraft, seven switches and three handles, with no Error/Fatal lines. Both main/playtest launchers now select D:/SeaplaneVR-Builds/cliff-entrance43-1/archive/Windows and pass DryRun. This supersedes the older launcher paragraph above; it remains initial readiness and mono visual evidence, not a played flight, stereo or full visual acceptance.

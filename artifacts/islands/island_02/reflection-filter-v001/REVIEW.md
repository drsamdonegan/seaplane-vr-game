# AAA154: softer lagoon reflections qualified for delivery

ReflectionFilter01 reduces the thin, harsh lines in the lagoon's reflected cliffs
while retaining broad ripples, turquoise water and the flowing light on the rock.
The agent selected this first candidate after native comparisons. It is saved and
fresh-session verified, but remains unassigned in the production map and has not
yet been packaged. This is not final user approval or completion of NI-AAA.

## Change and scope

The source is the current ShoreGrade01 water material, copied into
`/Game/SeaplaneVR/Islands/Island02/ReflectionFilter_V1Trial` as
`M_ReflectionFilter01` and `MI_ReflectionFilter01`. The only recorded graph change
is the code of Custom27, the existing local lagoon cubemap reflection. Instead of
always sampling at roughness*7, it queries actual cube dimensions and uses the
larger of that mip and the pixel footprint of the reflection direction. It clamps
to available mips. No textures, samplers, graph links, outputs or material settings
were added or changed. All instance parameters were preserved and checked.

The existing local mask and early return remain: outside the lagoon ellipse the
node returns its unchanged input. Water normal, roughness, opacity, colour/depth,
foam, displacement, exterior reflection and home-water code are unchanged. This
is a reflection-sampling filter, not a global renderer/AA change. No geometry,
collision, controls, jetty, sun/sky or cliff-caustic assets were changed.

Both candidate assets explicitly saved. Compilation returned zero errors;
5,085 pixel instructions,190 vertex instructions,16 samplers. Graph signature:
`76563a07224c43a23c3ead3af7d2c6e3474a28612c9c144c752cb18b3a1137dd`.

## Native visual review

Original photo2 was reopened for low-angle water. Native matched1280x900 images
were opened for original/candidate float-water, jetty, arch and aerial views.
The thin reflection breakup is softer near the jetty and through the arch;
the large reflected shapes remain visible, and aerial appearance changes little.
The settled original/candidate home view shows consistent water appearance.
These comparisons hold camera and render settings, but animation phases differ.

The first candidate home image was captured before textures on the plane/tree
had settled. It is retained as an unsuitable home comparison, not hidden or called
a rendering regression. The later same-camera candidate image was taken after
the original home view and a complete motion review, with textures present.

Two36-second native camera glides each captured120 actual2038x788 viewport images.
Both cover the complete6m lateral path, with native callbacks reaching fractions
0 and1; path positions independently match capture metadata. Largest request gaps
are0.404seconds for candidate and0.431seconds for original. Native callback/world,
camera and editor-setting restoration passed for both. These are sampled motion
views, not full-frame-rate video, aircraft movement or stereo evidence.

Original and candidate frames000/060/119 were opened, plus candidate059/061 to
inspect adjacent samples. Two13-frame contact sheets were also opened. The reviewed
samples retain broad reflection structure and changing ripples; no gross abrupt
change is apparent there. This does not prove absence of every temporal artifact.
The half-size GIFs retain all120 images and rounded request-to-request durations,
with256-colour quantization; unmodified originals are in the evidence archive.

## Cost and persistence

Twelve240-frame native editor profiles use ABBA order at three cameras, no screenshot
capture during timings, csv.Benchmark=0, three-second warmups. All2,880 raw rows are
retained. Original settings, material binding, camera and625-actor world restored.

| View | Original GPU medians (ms) | Candidate GPU medians (ms) | Difference of means |
|---|---|---|---|
| Lagoon float |11.83985 /11.84360|11.77525 /11.81415|-0.047025ms|
| Arch passage |15.94825 /15.85920|15.97015 /15.93905|+0.050875ms|
| Aerial |14.24060 /14.37035|14.60915 /14.47825|+0.238225ms|

These are monoscopic D3D11SM5 editor measurements with animation phase variation,
not clean packaged90Hz or headset evidence. The CSV lacks per-row View pose columns;
the native callback holds the camera/material, so this is not a CSV pose proof.

After closing editor26572, fresh editor16856 loaded the original production world,
verified both candidate package hashes, the recorded full graph, parent and all
instance parameter arrays, then showed the candidate in a fresh float-water image.
That image was opened and retained. Both sessions restored/reloaded the complete
canonical production world before closing normally; both processes are absent.
No8000/9876 listeners or other GPU owner remained at audit.

## Preservation and failures

Production map3dee2a64/BuiltData and24 selected packages,19 unrelated tracked files,
31 external files and both launcher selectors remain exact. Only two new unassigned
material packages and the scoped helper route were added. Current playable remains
`D:/SeaplaneVR-Builds/new-island-lagoon-light-1/archive/Windows`.
No C++/Blueprint changes, new package or launch-selection change this turn.

Initial launch lacked EngineRoot and failed before creating an editor; passing the
known5.8 path corrected it. First MCP discovery reached the same live editor before
its listener existed; later discovery succeeded without another launch. Both motion
clients exited0 after successful native results but printed HTTP session-termination
202. Full native receipts and subsequent625-world checks establish completion; this
message is not treated as native motion failure or silently omitted.

`native-evidence.zip` holds552 files, all independently hashed against the sources.
It includes all raw captures, callbacks, timings' native completion, executed helper
versions, restores, and both editor logs. The12 CSVs are also retained here.
Disk C had303,648,768bytes free at close; D had about1.125TB. Keep new heavy artifacts
on the existing D-backed paths and inspect build-space needs before cooking.

## Exact continuation

Read qualification.json and preserve the existing current-package baseline.
Deliver this exact candidate: apply only the reviewed sea material binding, save
the map with rollback, verify full-world and fresh-session persistence, then build,
audit and launch a new package. Keep the current package/selectors until the new
delivery is verified. No additional shader variant or unchanged timing loop is
needed by this evidence. Preserve all earlier rejected foam/bedrock/scatter/fairing
caps and the accepted cliffs. Full NI-AAA remains active and incomplete.

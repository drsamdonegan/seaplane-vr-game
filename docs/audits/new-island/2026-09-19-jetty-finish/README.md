# JettyFinish01 — smoother barrel and rope surfaces

The barrel sides, bands, lashings and fenders now have rounded shading. The existing wood
texture, flat end caps, dimensions and docking layout are preserved.

![Current packaged jetty](packaged-jetty_close.png)

[Before](baseline-close-1-jetty_close.png), [current deck](packaged-jetty_deck.png),
[beach](packaged-beach_to_water.png), [moving side pass](jetty-candidate-motion.webp).

Source and native checks cover every triangle corner and UV: geometry differences are
zero across 53,832 triangles. Wood normals are exact; curved normals match the source
within 0.31 degrees of packing precision. All material graphs remain unchanged. Sixteen
static contacts, jetty anchor, shore-link endpoint and motion properties are preserved.
Original and candidate contact probes match in the same session. The trace's lazy default
physics-material resolution is documented in contact-resolution.json; no physical override
changed. This is a surface revision, with no added triangles or new shader operations.

Native save and a fresh editor verification pass. Map SHA `b7d537a03a097ba331dbeff92d091891ae7b2df8c25c71872801e0925cad8662`.
Both launchers select `D:\SeaplaneVR-Builds\new-island-jetty-finish-1\archive\Windows`. Full source/cook/archive verification passes;
package receipt SHA `13de240769c5cd63623eda0ab8ee740932f2adb193c0449e9b2c9190582efb9b`. Three packaged camera pairs, three
600-frame CSVs and normal startup pass. GPU medians: jetty_close 4.5916ms, jetty_deck 4.6822ms, beach_to_water 10.6281ms. These are mono RTX 3070
measurements, not headset performance or a flown arrival.

The moving review retains 46 original native frames and their timing; samples 3, 24 and
43 were inspected. It is sparse camera evidence, not a full-rate flicker/bobbing pass.
The [evidence manifest](evidence-manifest.json) lists 214 raw entries and
15 inspected images. [Preservation](preservation.json) verifies 337
prior files unchanged, with only the map and two launcher selectors changing. The previous
playable archive and all seven unrelated working edits are preserved.

NI-AAA remains active. The next art pass addresses the beach's isolated grey pebble clusters
and uniform sand transition. Fine paint relief, the existing arch-water strip, full-rate
motion, played arrival, headset performance and final user visual approval remain open.
The existing static lagoon reflection is retained until a substantive scene refresh.

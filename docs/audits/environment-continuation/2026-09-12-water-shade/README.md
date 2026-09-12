# Shallow-water colour in shade - 2026-09-12

WaterScatter_V1 adds restrained depth- and view-path-dependent teal ambient scattering to the current material. The final pass keeps more colour under the pier and beside shaded limestone while preserving the clear-to-teal-to-blue gradient, waves, fine froth, refraction, caustics and 995 grounded marine instances. This is an approximate optical/art-direction contribution, not a physically exact scattering model.

The initial trial produced a distant cyan band and was rejected. The selected refinement attenuates long view paths. Eight refined and four fresh-load views were inspected; four of 58 sparse mono motion frames were reviewed. Broad angular geometric shadows remain. The environment has not met the full AAA target.

A preceding shadow-bias trial changed the sun from 0.5/0.5 to 0.15/0.25. All five before/after pairs were inspected: the broad water shapes remained and cliff self-shadowing increased. Original bias values were restored. Both rejected trials are preserved.

Native compilation, world preservation, explicit save and fresh audit passed. Fresh editor19488 reported zero unbuilt light and primitive interactions. Map SHA256 22790c0fea77d8e5a302a202ddbb009d9c6bff49586b4d68bee9ac123dd607ca; 529 actors / 1665 packages. Editor closed through the verified helper. No C++ or Blueprint changes. Collision, controls and aircraft preserved.

Six paired mono cost samples showed no consistent increase: beach deltas -0.05535/+0.0077/-0.00205 ms; close -0.01385/-0.002/+0.0093 ms. RTX3070/D3D11 SM5/editor100%; no headset performance claim. Physical PSVR2 testing remains user-reported complete.

Evidence ZIP: 268,929,669 bytes, SHA256 65b75d808bc4d413e090e2357ff3ecb4e38f4af4dfe782b7a93ca3a8408e1f81. Every entry reopened and hash-verified; index.json records each file.

Playable integration passed: water-shade1-1 from d82cbe92 built in189.99s/native0. Strict checks after startup passed:51files/2513798605bytes/1589cooked headers. Startup18512exit0; actual diagnostic PNG inspected. Both launchers now select this build; DryRun passes at existing0.7density/4xMSAA. Runtime executable SHA256 remains 0f773d4c030adb518eba70bfa73d6dbc92c64b42525fa413b470260d5cbde39a. No new played-journey/headset claim. Package evidence ZIP1,174,497bytes, SHA25639848dd3bf0f7706605fe51877395d2f17c1ad60237eb2d9cbbd404c269cbd89, every entry verified. Next substantive work: cliff geometry/shader cost, small ledges, basal joins and broad shadow shapes; do not repeat rejected shadow bias/resolution/filter trials.

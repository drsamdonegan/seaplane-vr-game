# Saved beach gravel contacts

Extended the existing beach gravel mask to the 24 saved cliff-foot rocks using Unreal MCP. The original 15 gravel pockets, texture sources, physical tiling, colour, normal and roughness logic remain intact. Two copied material assets in BeachDetail_V2 contain the extended mask; only the production beach material binding changes in the map. No geometry, collision, navigation, water, forest or aircraft changes occur. This continues the existing gravel study at source1/native2 of cap3; no parked campaign is reopened.

Three before/after views show improved sand-to-rock contact. Two fresh-editor views confirm persistence. Dark rock faces, repeated rock shapes and regular cliff shelves remain below the AAA target. The reference images remain style and rough-shape guidance, not a scale requirement.

Material compilation reports no errors, 14 samplers, 2044 pixel instructions and 357 vertex instructions. Six finite 240-frame material A/B captures restore camera, CVars and package state. Candidate-minus-previous base-pass medians are +0.01070 / +0.00200 / +0.00710ms, with zero added draw calls. Candidate whole-scene GPU medians are 8.24370 / 8.25705 / 8.24880ms on mono RTX3070 D3D11 SM5. These are not PSVR2 stereo 90Hz acceptance.

SAVE changes only the map after the two new material assets were explicitly saved. Fresh editor41204 verifies 368 actors and all 1309 package hashes clean, then closes normally. Map SHA256 c58a5186455bb8b9e7fa6b9186b382475ba76fcbca92ae7f1431c6e3b1c478a4. All 1308 non-map packages match their prepared/saved hashes. No C++ or Blueprint change occurred; prior main build and focused 21/21 tests remain the relevant code evidence, not a new test run.

Next inspect saved lighting, ambient fill and exposure at beach height to distinguish lighting from material causes of the dark rock faces before choosing a bounded correction. Check existing runbook budgets first; retain all parked caps and protected geometry/routes. Full AAA, current combined packaging and actual PSVR2 journey acceptance remain open.

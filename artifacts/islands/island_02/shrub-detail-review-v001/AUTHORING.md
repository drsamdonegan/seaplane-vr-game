# AAA104 fine intermediate shrub foliage

Read RESUME.md and candidate.json. This is a retained candidate, not production delivery.

Official Blender MCP source.py inspect writes original arrays; author preserves all wood
and all LOD0/1/3 arrays and makes onlyLOD2 foliage from original fine cards. Consecutive
triangles sharing a position/UV fan anchor reconstruct7311cards in2437triplets. The selected
plane cycles0/1/2 by sprig index. No card enlargement, new atlas, density placement or tint.
It saves/reopens and checks exact arrays; twelve FBX/NPZ exports use existing crown exporter.

Official serial Unreal SHRUB_DETAIL1_ operations: OPEN inspects exact production, IMPORT_00,
IMPORT_01,IMPORT_02 duplicate existing assets and replace onlyLOD2. These imports already
exist and must not be repeated. verify-native.py uses systemPython (numpy), matches oriented
triangles including positions/UVs/normals. VERIFY_SAVED_ASSETS checks every saved render buffer,
materials, screen sizes and build settings against import receipts in a fresh editor.
SELECT_ALL previews six component references; poses/customdata/material overrides exact.
VIEW_* uses views.json. Optional finite MOTION_START_WALL or TIMING_START restores camera/
settings and exact preview. RESTORE/CLOSE reload unchanged production; no map save available.

Launch a fresh sole owner with launch-owned.ps1 -SessionName aaa104-shrub-detail-N only after
existing owners/listeners are confirmed gone. Canonical gate1/editor-process.json is updated
by launcher, so historical gate1 PID must come from archived run receipts. Three nativeowners
24340 diagnostic,17328 author/review,8680 freshverify and Blender19648 all closed.

39 motion frames exist; only004/020/037 visually inspected. Close ABAB adds .061/.11665ms
median GPU, but firstbaseline raw hitch719.94msGPU remains. This is partial mono evidence.
Do not claim stable90Hz or full temporal/VR acceptance. Broad runtime timing comes with
integration. Retain old current package until candidate passes delivery checks.

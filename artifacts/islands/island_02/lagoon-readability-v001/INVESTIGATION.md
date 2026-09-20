# AAA44 — integrated scene comparison and lagoon readability

Previous turn is PROGRESS: verified commit 9908763d delivers BeachTufts02 and a
current art+combat package. The goal API now reports ACTIVE. No historical blocker.

Fresh packaged review runtime-aaa44-integrated-1 inspected whole_island,
lagoon_overhead, entrance_taxi, beach_to_water and canopy_detail. Each has a verified
600-frame 1600x900 mono CSV. This is an integrated visual baseline, not normal play.
Compared original photo 4 and later compact photos 1 and 5, actually viewed this turn.

The wooded rim and intimate enclosure are established. Water is the larger immediate
gap: broad featureless areas hide the seabed, a conspicuous angular blue boundary
appears in the entrance view, and the overhead lagoon has dark blocky shapes. First
distinguish surface rendering from legitimate reflected/shadowed geometry and the
diagnostic camera. Do not repeat rejected AAA35 depth/fog or AAA42 radiance controls.
Retain approved cliffs, beach grass/contact, tree geometry/wind, navigation and combat.

ColumnExtinction02 now saved by editor1796. It changes only Custom22's final opacity
override from screen-derived depth to actual destination bathymetry column depth.
Outside the destination atlas its mask is zero and the original return value remains.
This differs from the rejected AAA35 six-depth-reroute and AAA42 radiance controls.
ColumnExtinction01 is a frozen42-second comparison only; never assign it for production.
The live02 parent duplicates the actual production parent and retains seven Time edges,
all other represented graph fields, instance parameters/overrides and reflection flags.
Original graph signature2be9b397...; live5fcdc40e...; see live-prepared.json for full proof.

Five fixed-time pairs inspected: entrance boundary removed; overhead/beach/shelf/home
water visually consistent. Do not claim whole-image equality; foliage/other material
appearance differs transiently. First frozen-entrance-1 capture is invalid/excluded.
Animated live entrance and motion frames003/022/039 inspected;41frames retained.
ABAB600frames restored cleanly: GPU19.1478/19.2716/19.28255/19.32335ms, water~.202ms,
917draws each. Small total drift, no attributable water increase or headset acceptance.
Use .runtime_logs/blender-mcp-venv/Scripts/python.exe for capture-motion.py; standard
Python lacks mcp and exited before editor contact. Session HTTP202 on close did not
prevent the completed/restored motion evidence.

Saved mapb08c97f54cd73c2c059c80e5928e46daca3ec28ca662acf976b03eb267068f1e;
BuiltData148e438f... exact. Single GEN_Sea material binding; all593actor fields otherwise
exact including Guns.210protected/31external files pinned. Source master,18tree
derivatives and supplementaryBeachTufts02 unchanged; saved-candidate.json owns hashes.
Author1796 closed; fresh owner24484 now starts. Next serial LOAD_SAVED, entrance pixels,
close, preservation, current package/runtime verification and launcher selection.
Both launchers still new-island-beach-tufts-1. NI-AAA remains unfinished.

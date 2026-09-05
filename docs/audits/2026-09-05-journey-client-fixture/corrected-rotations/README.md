# Corrected fixture rotations and measured spawn margin

Actual MCP repair in PID36416 retained all six actors. The aircraft and Start
now independently read pitch0/yaw90/roll0, with native quaternion and transformed
basis proof. Only the fixture Start moved from Z208 to210cm: the native editor
probe at208 showed initial penetration; at210 it found an upward support normal
after1.999992cm and no blocking object overlap. Frozen Blender source remains208.
The stable authored identity advanced to v2. The original light, local anchors,
named collision profiles, aircraft data and other maps remained unchanged.

Fresh PID3896 passed the read-only rotation audit, then the canonical fixture
AUDIT, both against identical corrected map bytes12cde185…17faaf. Raw outer MCP
receipts, complete builder evidence, exact map/data, measured probe and executed
recipe/helper/native-source bytes are archived without newline conversion.
Large dependency assets and DLLs remain hash-bound in the unmodified receipts.

Earlier fixture world-orientation PASS claims that used the same erroneous
positional Rotator constructor for authoring and checking are invalid. Those
archives remain immutable. Their independently established asset geometry,
collision-profile and byte-identity evidence is not rewritten. These new native
basis checks replace the affected world-pose claims.

This archive proves saved editor repair and fresh reopen, not playable acceptance.
The separate second client attempt subsequently spawned a possessed explorer but
failed its mapped resume transition; its raw evidence is outside this archive.
Boarding, gangway STOW, fullworld flight, appearance/performance and PSVR2 remain
separate requirements.

# Lagoon light contrast — saved candidate

Current packaged waterline and beach views were reopened alongside compact
reference 6. The reference has stronger separation between sunlit rock and
sheltered walls. Six new native views compare the existing local fill at 3.0,
no fill, and a reduced fill at 0.9 from the same two cameras.

The 3.0 fill makes the waterline view's shaded right cliff broadly warm and flat.
No fill restores relief but makes the shaded beach and jetty noticeably cool and
dim. The 0.9 candidate retains modest warmth and readable shore detail with
stronger shaded-wall depth. All six views were opened. Retain 0.9 for moving
review and delivery; this is agent visual assessment, not final user acceptance.
Water/caustic animation phase is not locked, so those pixel differences are not
attributed solely to the fill change. No performance improvement is claimed.

Native inspection confirms a 100m local fill radius, no shadow casting, zero
specular/indirect contribution, and falloff exponent 2. The sun has three cascades
over 1200m with shadows enabled. Sun/sky and accepted cliff materials were not
changed. A full 625-actor world comparison finds exactly one changed field:
Island02_CoveFill_BeachBounce intensity 3.0 to float32 0.8999999761581421.

The candidate map L_LagoonLight01 was saved and reopened, then verified in a
separate editor process. Its SHA256 is
da06fc3ddc0c36d91461b1d7804d7bfa23d6ebf2087f1dd0abd847b24fcd3c9d.
The destination folder already contained five older tracked assets; they match
HEAD exactly and were not edited. Only L_LagoonLight01 is new. Do not confuse it
with the older L_Island02LagoonLight01 map in that folder.

The first host state update hit a cp1252 decode error before writing; UTF8 fixed
it. The initial 0.9 setter check incorrectly compared float32 with Python float64;
the exact expected float32 readback was verified, and whole-world comparison
passed. Both failure records are retained. No engine restart was used to hide a
mutation or a failed check.

The canonical map was restored after both editor sessions. Production source,
map, BuiltData, 24 selected assets, 19 unrelated files, 31 external files and both
launch selectors remain exact. No C++/Blueprint, geometry or material changes.
The playable package remains shore-release-2 and still uses fill 3.0.

Next: apply this exact one-field candidate in a bounded moving lagoon/beach
review, then promote with rollback, save/reopen and package verification. Avoid
another intensity sweep. Whole-goal visual, played journey and stereo exits remain
open; this candidate alone does not establish AAA completion.

# AAA61 — entrance seabed and grazing water trial

Previous goal turn: PROGRESS. Actual source profiles established a floor boundary,
and the delivered half-length jetty was verified without shortening it again.

The saved ShorelineForm01 source was read through official Blender MCP and compared
exactly with native export positions, topology and material roles. Centreline source
rays miss through Z-95m at local Y50–58m; Y60 hits Z-11.0828m. The inherited atlas's
45m value outside that boundary was uncovered fallback, not measured terrain.

EntranceApron01 is a separate submerged mesh, not a full-master replacement. It
underlaps the lagoon floor and slopes out to Z-46m, below the existing ocean bed.
Its footprint is X±80m/Y-100..100m; highest point Z-10.4748m. Curved grading and
subtle broad relief avoid a shallow rectangular platform. Existing cliffs are intact.
Source e8b63497be29fb6d48ed5fbb99f3dbf04c0ecdbc8bcfb74b685e2970020a55d4.
Native 64,000 triangles have exact source corner positions and UVs; maximum packed
normal error .3733 degrees. 51 complex collision probes match within .000177cm;
sampled centre/±5m lanes have at least 9.366m depth. These are not swept-plane or
played-taxi checks. Reuse the existing MI_ShoreFinish03 seabed material.

The new atlas takes the minimum of retained measured depth and the new actual mesh.
76,011 raw pixels change; all other raw pixels remain exact. No fabricated optical-only
shallows. Two base comparisons: Original water with this atlas and Optics06 with it.
Geometry alone reduces the exit rectangle but does not remove it. Updated atlas alone
does not remove it either. Optics06 removes it but retains the opaque aerial regression.

Grazing07 fades only the extra correction over view cosine .12–.30 in Custom3/22/24.
It restores aerial depth but leaves a faint rectangular edge at water level. Grazing08
moves the fade to .30–.45: inspected exit has smooth reflection edges and the aerial
regains bowl variation. However, moving exit frame15 still has a sharp horizontal mouth
transition. NI-V60-TRANSITION-01 remains open despite actual continuous seabed and atlas.
This narrows the next investigation to shader/reflection transitions at the entrance.
Do not promote this trial or claim the full water fix. Next: isolate reflection/region
blend behavior on Grazing08, compare exit motion and close shore/downward views, then
verify from a fresh editor and package only a coherent accepted improvement.

One source revision, four water trial materials, 11 native packages. All are saved;
scene restored to AAA58. The production map, BuiltData and launcher selections remain
unchanged. The user's 18.5m rickety jetty and all 593 original actors are preserved.
No C++/Blueprint changes, performance claim, new package, headset or user acceptance.

Operational evidence: source owner852 crashed in Blender libraries.write(scene), before
creating any target file; crash retained. Owner18820 used isolated Save As, reopened and
exported successfully, then closed clean. Owner23584 was the earlier read-only inspection.
No saved master was overwritten. Initial Unreal request lacked ART_ROCK_PATCH dispatch
prefix and was rejected before mutation. Native19752 handled all trial edits, restored
the original world and closed. Motion71frames restored camera/settings/world successfully;
MCP session termination emitted202 after successful completion, not a scene failure.

See docs/audits/new-island/2026-09-21-bed-apron for raw evidence and actual-view ledger.

Fresh owner17552 verified all four parent graphs/instance parents, saved mesh metadata,
material/count and all11package hashes, then closed. Preservation verifies350protected,
31external files and2selectors exact. A host verification attempt treated PowerShell's
empty Get-Process result as an error; inventory was corrected to filter a full process
list and successfully verified no remaining owner. No asset change resulted.

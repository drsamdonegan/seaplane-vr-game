# Shoreline-aware cliff light delivery — AAA99

Integrate the retained AAA98 BeachLight01 material without changing its assets.
Read ../beach-surface-v001/AUTHORING.md for the actual reference/native comparisons,
native16384ray field, distance approximation, matched moving review and timing.

Only terrain Island02_Continuous69_Diagnostic slot0 changes from ReflectedCaustics02
to BeachLight01. Every other observed field in the625actor world remains exact.
The original rock nodes and material outputs remain; the added distance multiplier
softens reflected light behind the dry beach. Near-water caustics keep their motion.
Production map2134beaf4641efb94dc17acca79814784e7ee2d85aac0f7cab61b2c02a7d278d,
BuiltData148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589.
JourneyBeforeBeachLight.umap.rollback retains prior mapf123ba8a.

The serial native helper verifies the full original world and saved candidate,
guards in-place promotion, explicitly saves, reloads and compares the complete
world again. Never use SaveAs or rerun promotion over a saved receipt. Owner3076
performed promotion and closed. Fresh owner17052 is used for independent production
reopen, candidate graph/package verification and an actual shore capture.

Reproduction uses unique aaa99-beach-light-delivery-N owners and official serial
NewIslandTools.operate ART_ROCK_PATCH_BEACH_LIGHT_DELIVERY1_OPEN_PRODUCTION,
VERIFY_ASSETS, VIEW_SHORE and CLOSE. No new material authoring or source geometry
work is necessary. Water sunlight/ripples,1757plants,15coastal rocks,18.5m jetty,
home environment and gameplay source remain unchanged. No C++/Blueprint changes.

Delivery helpers derive from AAA97 and preserve full source/cook/archive checks,
startup contracts and unrelated files. verify-cook.py explicitly includes all
three BeachLight assets and all three LagoonSunlight assets, supplementing graph
dependency enumeration for custom TextureObject inputs. Four packaged views cover
shore, beach detail, beach-to-water and home water; each has600pose-verified frames.

The packaged moving review follows AAA98's actual beach-facing waterline path,
with180poses,19screenshots and1200telemetry frames. The first pose waits240extra
frames before its image, addressing the diagnostic teleport/streaming ambiguity
seen in earlier captures. This is settling time for a diagnostic view, not proof
of continuous arrival or an engine streaming fix. Preserve that gameplay evidence
gap. Do not claim complete temporal or stereo90Hz acceptance from these checks.

The two launchers change only after package, startup, static/moving visual and
preservation checks pass. Keep the previous lagoon-sunlight-1 archive intact.
Read RESUME.md and the dated audit for final delivery receipts and exact next work.
The full AAA01..08 objective remains active, including reference-led beach/shallows/
canopy/light finish, entrance contrast, played arrival/taxi/escape, performance and
final user visual review. This integration does not complete that goal.

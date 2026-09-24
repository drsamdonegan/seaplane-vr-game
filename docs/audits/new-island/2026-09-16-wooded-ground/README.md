# Current ground boundary and wooded slope coverage

NI-AAA progress, 2026-09-16. The approved tree replacement remains intact: all822plants,
their prototypes/materials/poses, V34 terrain, arch, water and jetty are unchanged.

The ground atlas still described older geometry after the retained V34 deformation.
Blender MCP regenerated its distance field from all17current ground footprints on the
same1024square grid. A packed texture-only Blender source was saved/reopened and its
pixels verified. The full840objectc25 source was unchanged.

The boundary correction alone improved placement but left a pale rim. A second native
candidate admits soil on moderate wooded slopes (normalZ fade0.62..0.90) and narrows the
bare physical ground edge (0.65..3m). Existing noise, textures, lighting and cliff-face
materials remain unchanged. This improves the forest floor while retaining steep rock.

| Comparison | Original | Current boundary only | Wider wooded soil |
|---|---|---|---|
| Aerial | [before](old-aerial.png) | [boundary](boundary-aerial.png) | [coverage](coverage-aerial.png) |
| Close rim | [before](old-close.png) | [boundary](boundary-close.png) | [coverage](coverage-close.png) |

[Crown and arch](coverage-crown.png) shows the transition from wooded ground to exposed
cliff. Seven actual native stills were inspected with matched pair camera definitions.

The moving check captured52native frames over a25.38m lateral path. Reviewed samples:
[start](motion-000.png), [one third](motion-017.png), [two thirds](motion-034.png),
[end](motion-051.png). The soil remains attached to terrain in these samples; sparse
captures do not establish flicker-free full-speed or headset quality. The native runner
restored all temporary bindings, camera settings and clean package state.

Three paired desktop GPU median differences were+0.0032,+0.0334,-0.06725ms, candidate
minus baseline. Both shaders use2106pixel instructions,354vertex instructions and13samplers.
No material-cost regression is evident in this limited D3D11SM5 mono-editor comparison.
These are not VR measurements or full environment performance acceptance.

[Qualification](qualification.json) records exact inputs and hashes. Source/pipeline:
`artifacts/islands/island_02/ground-feather-v003/`. Full evidence is archived in raw.zip
when the clean retained checkpoint is completed. The first host motion launcher failed
to resolve its relocated relative path before any MCP request; its root was corrected,
and the sole actual motion run completed normally.

Remaining AAA work includes the bright shoreline band, regular/thin cliff layers,
simple exposed crest shapes, existing outer-coast streaks, lighting/reflections, jetty
and camp detail, final moving/playable delivery, and the user's environment review.
This is a bounded visual improvement, not final AAA approval.

## Retained result

SurfaceV9 saved/reopened and audited. Map SHA256:
`44979cc7a4d89646e0f89ff453a65d1c0e23273641f5a79d31f1cadd6477ce50`.
[Reopened aerial](reopened-aerial.png) and [reopened close](reopened-close.png) preserve
the qualified appearance. All822plants remain exact. Native105terrain/arch contacts,
19depth samples,7clear route sweeps,jetty,canopy,water and home preservation pass.
Only corresponding destination material paths changed; the terrain and gameplay
geometry remain identical. Sevennewnativepackages were saved (threeboundary,two
coverage,twoSurfaceV9instances), plus the map. No C++/Blueprint changes.

Blender16052 and Unreal15356 closed normally. The Unreal close receipt was written
before its expected transport disconnect; fresh owner/listener inventory is empty.
Public launcher still selects lagoon-ripples1-1. No new playable package is claimed.

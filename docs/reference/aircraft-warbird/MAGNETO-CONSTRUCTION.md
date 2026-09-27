# Magneto accessory construction

Updated 26 September 2026. Preserved magneto-review02 is a natively reviewed,
saved/reopened construction source with 112 separate parts and an impulse coupling.
Its solid/dependency/pose and selected surface checks passed; assembled, internal
and impulse views were inspected. Source SHA256:
`74a8f5abe3f37ec6cb658f66f4b0242c02b723b004f3b01cd4e2136595a7042b`.
`reopen-magneto-02-result.json` records the reopened audit. Later wiring edits in
`magneto.py` are still draft work and are not present in that preserved source.
See [dual magneto installation](MAGNETO-INSTALLATION.md) for its engine integration.

## Reference record

The [FAA Powerplant ignition chapter](https://www.faa.gov/sites/faa.gov/files/06_amtp_ch4.pdf)
was downloaded intact. Pages4-6,4-9,4-10 and4-11 were rendered and visually read:
the distributor terminal/firing-order relationship, nine-cylinder harness,
magneto cutaway and slotted flange mount. Local SHA256:
`c3320ebe06cd46dc336d0d79d9a277f29c83c1e01e519c8be693552eee433342`.

The [FAA induction chapter](https://www.faa.gov/sites/faa.gov/files/05_amtp_ch3.pdf)
was downloaded intact; page3-7 was rendered and visually read. Its radial
distribution-impeller diagram distinguishes direct crankshaft drive from a geared
high-speed supercharger. That distinction will inform the induction/accessory
installation, which is not built yet. Local SHA256:
`64e7992a65210c11b1bf46bd53e0b4206435ca726322ab786aa0dbb059aa8381`.

The figures establish component relationships, not dimensions for this original
design. No claim of reproducing a named historical magneto or certified engine.
The draft uses a two-pole rotor at2.25 times crank speed and18:81 distributor
reduction. The resulting distributor speed magnitude is one-half crank speed.
External gear direction and the eventual engine mounting drive still need an
integrated phase/rotation review. This arithmetic is not native fit acceptance.

## Draft parts and interfaces

The candidate includes a slotted flange housing, removable bearing plate, shaft
and drive tang, permanent magnet, fixed pole shoes and core, separate bobbin,
primary/secondary winding packs and insulating wrap, reduction gears and key,
breaker plate/cam/contact arm/contact buttons/leaf spring, condenser can/pack/ends,
gear and breaker covers, insulated distributor rotor and copper contact finger,
brush/spring, nine terminals, lead insulators and glands, and separate hardware.
The fine secondary wire is a winding pack; it is not represented by implausibly
large individual wire turns. Native smoothing/material treatment remains pending.

Nine connector records map terminal positions to the1-3-5-7-9-2-4-6-8 cylinder
sequence. The high-voltage rotor contact is insulated from the grounded spindle;
the spindle ends in a blind socket below the conductor. External harnesses and
the coil's internal lead terminations remain unbuilt.

## Historical first native review queue

1. Inspect the fresh official MCP scene, then run `author.build_magneto` and the
   generic solid/dependency/pose audit. Correct construction errors before images.
2. Inspect assembled and exposed interiors (`magneto_assembled`,
   `magneto_internals`) at hand distance. The condenser/saddle, enlarged breaker
   plate and raised hollow cover were repositioned together during the offline
   design pass; confirm those supports and their receiving holes in actual meshes.
3. Check gear surface engagement, rotor/stator gap, winding clearances, terminal/
   finger/brush relationships, cover screw seats and actual bearing supports.
   Check every named dependency resolves; no service-ready claim from source count.
4. Add the impulse coupling and remaining lead terminations, then repeat image,
   fit and saved/reopened-source review. Add a reversed-side instance only after
   the representative module is sound.
5. Integrate with the accessory housing and coherent drives, then route both
   ignition harnesses, induction, exhaust, oil and fuel. Labels, purposeful wear,
   UVs and LODs follow the complete assembly.

The initial offline checkpoint used syntax compilation and
`magneto-layout-offline.json` pitch, speed and firing-order arithmetic. The native
magneto02 review supersedes that checkpoint. Full installed ignition timing and
wiring acceptance remain unfinished.

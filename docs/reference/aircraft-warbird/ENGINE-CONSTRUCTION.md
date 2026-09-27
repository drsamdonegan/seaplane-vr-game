# Engine construction reference record

The model is an original period-plausible nine-cylinder radial. Numeric geometry
in engine.json is a design estimate; it is not a certified engine, manufacturing
model, or exact Pratt & Whitney replica.

The [FAA Powerplant handbook, chapter 1](https://www.faa.gov/sites/faa.gov/files/03_amtp_ch1.pdf)
was downloaded intact and inspected as rendered pages 1-10, 1-12, 1-13, 1-18 and
1-19. Relevant construction facts informing the original model:

Local reference SHA256:
`2feea07de5e5658386f74c8b284640b8c6115712eed664028c78fe3623a99314`.

- The master rod surrounds the crankpin; the other rods attach through knuckle
  pins and bushings. Their motion is not identical to independent conventional rods.
- A hollow piston has pin bosses, a tubular pin, separate rings in grooves and
  retention/end plugs. The rings have an actual split and oil return routes.
- A single-row radial uses a cam ring with two tracks operating tappets, pushrods,
  rockers and separate intake/exhaust valves. Springs close the valves.
- The nine-cylinder four-lobe configuration turns the cam opposite the crankshaft;
  cylinder spacing is 40 degrees. The design's kinematic metadata must distinguish
  the cam from the crank rather than rotating every engine part together.

The FAA illustrations provide relationships, not all dimensions or this particular
engine's parts catalog. Materials, dimensions, housings, mounting features and
installation packaging remain original authored design decisions requiring visual
and assembly review. Repeated mechanisms are parameterized only after a complete
representative module is inspected assembled and disassembled.

Reference images and PDF are preserved under the D-backed artifact folder. They
are not imported as model geometry or textures. The aircraft and all new parts
are authored geometry, independent of the unresolved historical intake GLB.

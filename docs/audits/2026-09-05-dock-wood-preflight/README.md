# Dock material preflight parked

Three native preflight cycles made no persistent changes. Cycle1 found an enum
not exported to Python. Cycle2 found non-editable CompressionNone. Cycle3 passed
all requested reflected texture properties, then failed the UV-to-texture graph
connection at the requested Coordinates input name. The complete candidate never
compiled or imported. Source textures remain unchanged; no dock PBR package exists.

The actual input-name correction is source preparation for a later work pass.
Do not treat the existing constant-color timber placeholder as reference quality.

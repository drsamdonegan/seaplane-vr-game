# Dock material preflight — Pass2

Three native preflight attempts failed before persistent texture/material creation.
The current dock remains unchanged and the step is PARKED3/3 for this pass.

Attempt1 rejected the return value of Unreal's scalar setter. Installed5.8
MaterialEditingLibrary.cpp:1485 writes/updates the value but always returns false.
The recipe now relies on actual resolved-value and exact override-inventory readback.
Attempts2/3 fail comparison of `base_property_overrides` structs, including when the
empty comparison instance has the same parent. No shader compile error was reported
before these assertions. The next pass must inspect actual fields and Python struct
comparison semantics; no false success is claimed.143 source/basis and25 registration
controls pass. Raw receipts and script revisions are retained in the three directories.

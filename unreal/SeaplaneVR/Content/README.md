# Unreal content boundary

Binary `.uasset`/`.umap` files are created with the selected Windows UE 5.8.2+
candidate and tracked through Git LFS.

- `/Game/SeaplaneVR/` is hand-authored game content.
- `/Game/Generated/Island/` and `/Game/Generated/Aircraft/` are generated and may
  only be replaced by their scoped importers.
- `/Game/SeaplaneVR/Maps/L_VRTemplateBaseline` is an immutable duplicate of the
  selected engine's untouched VR Template map. Do not refactor it.

On the target Windows PC, migrate the untouched template's `/Game/VRTemplate`
folder, run `BuildScripts/InitializeProjectAssets.ps1`, then commit the resulting
baseline/map assets through LFS. No binary maps can be truthfully generated on the
current Mac because Unreal Editor is not installed here.

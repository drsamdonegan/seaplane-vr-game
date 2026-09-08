# Shared plan repository backup

The user requested all project changes pushed to `main` on 2026-09-08. The game
repository has its existing GitHub remote; the companion `Seaplanes` repository
has none. Its complete Git history and refs are therefore saved in the verified
`Seaplanes-2026-09-08.bundle`, tracked with Git LFS. The adjacent JSON records the
commit and SHA256. `shared-plan/` contains readable snapshots of the three current
planning documents; authority continues to live in the companion repository.

After downloading LFS objects, restore the companion alongside this game repo:

```powershell
git clone -b main docs/snapshots/Seaplanes-2026-09-08.bundle ../Seaplanes
```

Use a new destination directory if `../Seaplanes` already exists. The bundle
contains the full repository history and needs no pre-existing object database.
These snapshots preserve the plan at this checkpoint; later live updates still
belong to the companion repository. The game remains Unreal-only.

Local engine caches, raw diagnostic runs and redundant working backups stay on
disk under the repository's ignore rules. Reviewed evidence, native Content,
source assets, scripts and project configuration are versioned separately.

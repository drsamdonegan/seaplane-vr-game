# NEXT_ACTION

State: `RUN_STATE.json` = **IN_PROGRESS**, phase `MATCHING_LOOP`, iteration 36.
Every deliverable exists; three gates remain open. Work the list top-down.

## 1. Close the silhouette gap on REF_01 and REF_06  (defect D010)

Current: `REF_01` IoU **0.848**, `REF_06` **0.750**; the target is 0.90.
The macro form is right — the diff images show the remaining error is almost all along
the **canopy line at the cliff top**, where the reference's tree silhouette is taller and
more ragged than the current canopy.

```bash
open renders/final/silmask/REF_01_EXTERIOR_WIDE_diff.png
```

Green = render-only, red = reference-only. Act on whichever dominates the cliff-top band:

* red along the top → raise `CROWN` in `scripts/lib/foliage.py` and/or the canopy scale
  range in `scatter_canopy()` in `scripts/08_vegetation.py`;
* green along the top → lower them.

Then:

```bash
./scripts/rebuild_all.sh working --sun 6.6 --world 1.15 --exposure 0.18 --view Standard
/Applications/Blender.app/Contents/MacOS/Blender -b blender/Island_Master.blend --python scripts/11_silhouette.py -- renders/diagnostics/silNNN
```

Keep the change only if the aggregate improves without a regression elsewhere — the
plan-only shape solve was discarded under exactly this rule (see `reports/CHANGELOG.md`).

## 2. Replace the metric for REF_03 and REF_05  (defect D012)

Their reported IoU (0.202 / 0.608) is not meaningful: the reference land masks cover
92–96 % of frame, so "land vs not-land" carries almost no signal and penalises correct
framing that shows sky or water. Add to `scripts/lib/compare.py`:

* **REF_05** — a value-ratio score: mean luminance of the dark framing walls over mean
  luminance of the sunlit interior. Reference measures **0.16**.
* **REF_03** — IoU of the **sky gap** only (the opening at the top of the bowl), not the
  land mask.

Wire both into `scripts/17_score.py` and re-score before judging either view.

## 3. Unreal runtime validation  (defect D017 — the only genuinely blocked item)

Unreal Engine is not installed in this environment, so this has **not** been done and is
not claimed. On a machine with Unreal 5.x:

```
py "<project>/exports/import_island_unreal.py"
```

Then work section 11 of `reports/UNREAL_IMPORT_GUIDE.md`: scale against the seaplane
proxy (1150 uu), arch clearance, beach and plateau traversal, no gap at sector joins,
Nanite state, and foliage rebuilt from `exports/foliage/*.csv`.
Set `UNREAL_RUNTIME_VALIDATION` in `ACCEPTANCE.json` from its results.

## Rebuilding from scratch

```bash
python3 scripts/01_reference_setup.py
./scripts/rebuild_all.sh working --sun 6.6 --world 1.15 --exposure 0.18 --view Standard
```

Everything is deterministic from `seed = 74219` and `scripts/lib/params.py`.

# Waterline contact diagnosis, 12 September 2026

No visual trial from this investigation was selected. The production water is restored to WaterRipple_V1 and the original dynamic shadow resolution remains2048. Two isolated WaterContact_V1 material assets remain unbound for reproducibility. No engine, renderer configuration, light direction, geometry or gameplay change was retained.

The dark shapes beside the left limestone waterline disappear when dynamic cascades are disabled. The sun is Movable; this identifies dynamic surface shadows, not a static-lightmap failure. Disabling refraction, using a valid unit normal, or switching to surface-volume translucency lighting did not remove the shapes. WaveStrength0 was an invalid zero-normal control and was rejected; it must not be interpreted as a flat unit normal. Original normal, scalar and lighting mode settings were subsequently restored.

Doubling cascaded-shadow resolution to4096 sharpened the edges but retained the broad shapes. Eight candidate views and two of58 sparse native motion frames were inspected. The final review rejected the small edge improvement relative to cost. Held beach comparisons added0.259–0.338ms; matched2m/10-degree movement added0.244–0.498ms. Close comparisons were mixed or negative, so no reliable close-view performance gain is claimed. These are mono editor comparisons, not PSVR2 measurements. ShadowDepths/GPU breakdown counters were unavailable/zero and cannot establish memory or pass-specific cost.

Evidence includes all controls, native world/package receipts, balanced timing CSVs and matching actual views. The initial suggestion to retain4096 was superseded by the full-scene review. The native restoration receipts are water-contact1-final-cvar-restore-1 and water-contact1-material-restore-1. The broad shadow appearance remains an unresolved visual issue. Preserve legitimate shadows while developing a better solution; do not disable them to pass a view.

The active art work continues with grounded submerged structure and the broader reference-directed environment. Physical PSVR2 testing is user-reported complete. FullAAA environment completion is unproven.

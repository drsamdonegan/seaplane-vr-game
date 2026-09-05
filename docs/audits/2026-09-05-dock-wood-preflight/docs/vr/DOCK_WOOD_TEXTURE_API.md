# Installed UE 5.8 dock texture property plan

This supplements `DOCK_WOOD_IMPORT.md` after the two retained, pre-mutation native
failures. It is source evidence; native preflight 3 and actual saved readback remain required.

The exact Python names below map to public properties with `EditAnywhere` and
`BlueprintReadWrite` in `Engine/Classes/Engine/Texture.h`, unless noted. The recipe
reads every name on all three transient Texture2Ds before writing any texture settings,
collects every failure, and refuses the entire plan if any required read fails.
It then writes and reads back every configured value. No unknown property is skipped.

| Python name | Native UPROPERTY | Intended value |
|---|---|---|
| srgb | SRGB | BaseColor true; Normal/ARM false |
| compression_settings | CompressionSettings | Default / Normalmap / Masks |
| lod_group | LODGroup | World / WorldNormalMap / WorldSpecular |
| lod_bias | LODBias | 0 |
| max_texture_size | MaxTextureSize | 0 |
| mip_gen_settings | MipGenSettings | SimpleAverage |
| filter | Filter | Default |
| address_x, address_y | AddressX, AddressY (`Texture2D.h`) | Wrap |
| flip_green_channel | bFlipGreenChannel | false |
| never_stream | NeverStream (`StreamableRenderAsset.h`) | false |
| compression_no_alpha | CompressionNoAlpha | true |
| use_legacy_gamma | bUseLegacyGamma | false |
| adjust_brightness, adjust_brightness_curve | AdjustBrightness, AdjustBrightnessCurve | 1, 1 |
| adjust_rgb_curve, adjust_saturation | AdjustRGBCurve, AdjustSaturation | 1, 1 |
| adjust_vibrance, adjust_hue | AdjustVibrance, AdjustHue | 0, 0 |
| adjust_min_alpha, adjust_max_alpha | AdjustMinAlpha, AdjustMaxAlpha | 0, 1 |
| normalize_normals (Normal only) | bNormalizeNormals | true |
| virtual_texture_streaming | VirtualTextureStreaming | false, set via native callable `SetVirtualTextureStreaming` |
| asset_import_data | AssetImportData | Read only (`VisibleAnywhere`); exact filename checked on imports |

Factory writes remain the five editor-visible properties `create_material`,
`compression_settings`, `flip_normal_map_green_channel`, `defer_compression`, and
`no_alpha`. All are declared with `EditAnywhere` in `TextureFactory.h` and read before
and after assignment. AssetImportTask properties remain the existing source-backed
synchronous, fresh-destination settings. No factory is reused or given automated settings.

Three native defaults are explicitly separate from Python-verified settings:

- `Texture.CompressionNone` is `UPROPERTY()` without editor/Blueprint visibility
  (`Texture.h:1331`). `Texture.cpp:172` initializes it false; the import factory copies
  its fresh `NoCompression` field (`EditorFactories.cpp:4064`). The recipe cannot read
  or write it, and does not claim a saved-value or platform pixel-format verification.
- `TextureFactory.NoCompression` is also `UPROPERTY()` without editor visibility.
  The recipe uses a fresh factory's native zero/default state. It does not assert a
  Python readback for that state. Ordinary compression mode is independently set and
  checked through the exposed `CompressionSettings` property.
- `TextureFactory.ColorSpaceMode` is transient and uses a non-exported enum. Its
  constructor sets Auto (`EditorFactories.cpp:2847`). Both native branches only set
  `Texture.SRGB`; they do not apply an additional decode transformation. The recipe
  explicitly sets and checks the required texture sRGB flag after import, then drains
  texture compilation before size/settings verification and saving.

Raw C++ property names do not bypass this restriction: `PyWrapperObject.cpp:754–756`
resolves reflected fields, then `PropertyAccessUtil.cpp:425–429` and `723–727` reject
read/write access without Edit or Blueprint visibility. The receipt records these
defaults under `native_default_only`; this is a limit of the verification, not an
assumed native property pass. Current stock compression policy and actual runtime
format/residency/performance are distinct facts.

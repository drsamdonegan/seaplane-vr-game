# Local right-cliff waterline correction

Source30 preserves the original rock below2m and fades into source29's corrected terminal by8m. Source31 restores its boundary normals. NativeV24 imported and matched all615,115 triangles, both UV channels and corner normals. Five candidate Unreal images and the terminal/side baselines were inspected. The whole-foot restoration reintroduces a broad shelf-like underside, so it was rejected. No collision binding, cost measurement or production save was performed. Exact native backup, restore, reference-checked purge and close all pass.

The saved scene remains519actors/1,560packages, map SHA256 `903f5456da797d61f83308b4aa04d0fecb0fc29f1815ba37ce1ec61a9b0a1320`. Both launchers still select the accepted `cliff-join27-1` package. No controls or aircraft changes were made. Unreal2184 and Blender13852 are closed at the checkpoint.

Five rays from actual source29 screenshot pixels identify the thin apron at approximately source X43–50,Y-303–-299,Z0.3–1.7m. Its triangles contain no boundary vertices. This changes the next action: correct that local projection rather than restore the whole lower rock volume.

Source32 tested local lowering but its short lower fade permits a negative vertical deformation derivative. It was not exported or imported. Source34 uses a10m lower transition instead, with analytic vertical derivative at least0.4. One thin triangle needed a4.144mm Z correction to agree with the analytically transformed normal. All615,115 final triangle orientations pass that comparison. Comparing normals only with their old directions was rejected as an inversion test: a valid shear can rotate an oblique face beyond90degrees. The failed diagnostic attempts remain in the archive.

Source34 changes32,915 of308,405 vertices, lowering the identified apron by at most3.9996m. Every X/Y coordinate, all1,682 boundary positions and all positions outside the local footprint remain exact. The four picked apron triangles are now entirely below water, from0.71m to3.71m deep. This is source evidence, not proof of the rendered contact.

Source35 restores the original boundary normals while preserving source34 geometry and both UV channels. Its contextual clay image was inspected and the FBX exported. Blender source SHA256 `5301e538f469641d53cb1130f0a2a83264fec3b1356f84198114df31a4c53f94`; FBX SHA256 `244bef92f8cb6dfd93f0110f4a566d43d2130aa0dbbdd25bf345fc1b3dab6913`. It is **not yet imported or accepted in Unreal**.

Next: prepare nativeV25 from source35, using `gates/mcp/right31-close-1` as the unchanged baseline and `right29-views.json` for matching cameras. Review actual terminal and side water contacts before collision, cost, motion, save and fresh-load checks. Upper ledges and material repetition remain unfinished. The shallow-water colour/gradient/foam/underwater-dressing request is now explicitly recorded in the project brief as the next priority after cliffs.

`evidence.zip` contains145 verified payloads;12 larger source files are hash-indexed and retained locally. Indexed-only files must not be deleted on the assumption that they are archived. Physical PSVR2 testing remains user-reported complete. Full environment completion is unproven.

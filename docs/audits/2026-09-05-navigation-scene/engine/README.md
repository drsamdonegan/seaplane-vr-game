# Current scene inventory through Unreal MCP

Fresh editor PID31792 loaded clean L_Island. The fixed read-only scene audit passed:300 editor actors plus7 noneditable world actors; exact136 proposed old world retirements,171 protected actors including two generated sea actors. All107 navigation package/source bindings remain unchanged. Registration and runtime/visual acceptance remain separate.

Separate native material queries confirm the existing dock consumer uses M_Island_Timber with constant linear base color(0.18,0.075,0.025), roughness0.72, no normal input and no world-position offset. This is selected for initial geometry/journey assembly only. Grain, planks, weathering and material visual quality remain unfinished. It is not a final graphics acceptance.

The production map must separately replace the observed Hero_Seaplane at exact StaticMeshActor_2345 and move the sole PlayerStart_0 from its old pose. Their native actor/component evidence is included in builder.json. Other unselected actors remain protected.

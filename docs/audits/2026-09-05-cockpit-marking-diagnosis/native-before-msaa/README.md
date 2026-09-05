# Native renderer baseline

Unreal MCP SearchCVars in PID10408 reports r.AntiAliasingMethod=4, r.ForwardShading=1, r.MSAACount=4, r.ScreenPercentage=0 and r.DynamicRes.OperationMode=0. The old r.DefaultFeature.AntiAliasing name is absent. MSAACount alone does not choose MSAA. These are current global CVars, not an effective FSceneView or render-target sample count.

Fresh saved-aircraft seat and offset/yaw115 views remain clear through the windscreen. Panel text is still fragmented at these views. Coaming dots are visible; source diagnosis identifies authored stitches. No geometry causation is claimed. The two fixed captures are a baseline for a single AA-selection correction; water, lights, materials, meshes and camera arguments must remain constant for that comparison.

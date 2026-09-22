from pathlib import Path
H=Path(__file__).parent;R=H.parents[3]
text='''**AAA130 — lagoon palette study IN PROGRESS. NI-AAA ACTIVE.**
Previous AAA129 PROGRESS: full remeshed beach/current package delivered; checkpoint7beebce0.
H130=artifacts/islands/island_02/lagoon-palette-v001; current production staysH129.
Read original photo3 and compact photo6. WaterColour/ShallowColour/DeepColour vector
parameters are all disconnected from active material outputs; do not tweak dead controls.
Palette study targets four RGB literals in active Custom20 local colour and Custom13
regional scattering. Approximate linear luminance changes<1%; preserve all depth,
transparency, wave, foam, reflection and caustic logic and both BeachRemesh01 atlas bindings.
Copies only, spatial masks retain home branches. Before/after home image required because
GEN_Sea is shared. Fresh integrated aerial/arrival/shore views before choosing revision.
Unreal24152 owns editor/MCP8000; no Blender/game owner. Router LAGOON_PALETTE1→H130.
NEXT OPEN current canonical625world and graph inspection, capture baseline aerial/
waterline/shore/home, then PREPARE_Turquoise01 and SELECT_Turquoise01 for matched views.
No source/map/package promotion yet. Both launchers remain beach-remesh-2.
Full AAA/playable arrival/stereo/user approval requirements remain open.
'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');assert '**AAA130 —' not in s;a=s.index('**AAA129 —');p.write_text(s[:a]+text+'\n'+s[a:],encoding='utf-8',newline='\n')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+text,encoding='utf-8',newline='\n')

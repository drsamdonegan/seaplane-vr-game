from pathlib import Path
H=Path(__file__).parent;R=H.parents[3]
block='''**AAA145 - shoreline production delivery IN PROGRESS; NI-AAA ACTIVE.**
H145=artifacts/islands/island_02/shore-release-v001; parenta62ca73d.
Reuses H144 qualified terrain LODs, water atlas, depth450 and392stone shifts.
Unique stage SHORE_RELEASE1. Baseline19unrelated/31external,2selectors/current
and candidate packages verified. Production save/reopen has explicit map rollback;
read production-manifest.json and native receipts for actual current save state.
Owner aaa145-shore-release-native-1 PID4060. Do not launch overlapping GPU work.
Next exact saved world/fresh reopen, current cook/package, affected near/far/approach
and moving runtime review/timings before launcher adoption. Keep canopy-distance-1
as rollback. Source bbca346d, no LOD regeneration. Whole NI-AAA stays active;
final user visuals, played arrival/berth and stereo performance remain open.

'''
p=R/'docs/goals/GAME-STATE.md';t=p.read_text(encoding='utf-8');i=t.index('**AAA144');p.write_bytes((t[:i]+block+t[i:]).encode())
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_bytes(('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE.\n\n'+block.rstrip()+'\n').encode())

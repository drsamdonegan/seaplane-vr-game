from pathlib import Path
R=Path('C:/Users/User/Desktop/seaplane-vr-game');p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');start=s.index('**AAA232 ACTIVE');end=s.index('**AAA231 DELIVERED',start)
block='''**AAA232 ACTIVE — home tree-base cleanup saved; packaging.**
H232 = artifacts/islands/island_02/home-soil-rim-v001 (D-backed).
Native isolation proved the large slit/oval marks are scanned tree-base soil
patches protruding through rock. They are not holes in the terrain. Five home-only
root material clones mask two low soil atlas charts; 21 group overrides, 66 LOD
sections checked. Original bark/root/crown graph nodes and outputs exact.
Six loaded native views accepted this scoped correction. Thin terrain caps and
small root remnants remain queued. The relaxed geometry01 study is NOT shipped.
HomeSoilRim01.blend saved/reopened; all 189 H231 source objects exact. Source SHA
b6d427d9a9b2ea720c0c1041478725aefd51de86a3290ef3f03c328f6cd46012.
Journey 685 actors saved/reopened; only 21 root material overrides changed. Map SHA
b2753fdce154a1042287594df66b2ee0a997326a833a79d54df357edbfbd814c.
Native editors/Blenders closed, dispatcher restored. Build home-soil-rim-1 active;
normal launchers still select H231 until six packaged scenery views are reviewed.
H232/NEXT.md owns continuation. No flight tests; whole NI-AAA remains incomplete.
Aircraft explicitly returned the slot after H231. No concurrent native work.

'''
p.write_text(s[:start]+block+s[end:],encoding='utf-8')

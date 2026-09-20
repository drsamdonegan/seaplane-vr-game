from pathlib import Path
H=Path(__file__).parent;P=H.with_name('coast-depth-v001')
s=(P/'perf.py').read_text(encoding='utf-8').replace("wanted=s['water_selected']", "wanted='Candidate'").replace("['Baseline','CoastExtinction02','Baseline','CoastExtinction02']", "['Baseline','Candidate','Baseline','Candidate']").replace('ABAB toggles only the sea material binding with exterior reflections.', 'ABAB compares original production water with shelf hidden against CoastShelf03 visible plus ClearShelf04. Trial actor remains present but not rendered in baseline.').replace('Water timing restores original preview','Geometry and water timing restores original preview')
(H/'perf.py').write_text(s,encoding='utf-8')
s=(P/'summarize-editor.py').read_text(encoding='utf-8').replace('aaa69-wateronly-cost-1','aaa71-fracture-cost-1').replace('Baseline/CoastExtinction02/Baseline/CoastExtinction02','Baseline/CoastShelf03+ClearShelf04/Baseline/CoastShelf03+ClearShelf04').replace('WATER_ABAB_METRICS_VERIFIED','COAST_FRACTURE_ABAB_METRICS_VERIFIED')
(H/'summarize-editor.py').write_text(s,encoding='utf-8')

from pathlib import Path
import py_compile
H=Path(__file__).parent;f=H/'native-pilot.py';c=f.read_text()
a=c.index("    probe=N.module('probe_journey_spawn');layout=N.config();controls=")
b=c.index("   elif mode=='RESTORE':",a)
save=c[a:b]
branch='''   elif mode=='SAVE_INPLACE':
    assert s['map']==canonical and s['selected'] and len(s['new'])==3 and not (H/'production-manifest.json').exists()
    assert read(H/'visual-review.json')['decision']=='retain_for_production' and read(H/'all-lod-contact.json')['result']=='UNDERSTOREY_ALL_LOD_FOUNDATIONS_PASS'
    actual=observe();study=json.loads(cleanpath(json.dumps(norm(json.loads(gzip.decompress((S/'world-isolated.json.gz').read_bytes()))))))
    def billboard_ids(w):
     w=copy.deepcopy(w)
     for ap in s['new']:w['actors'][ap]=json.loads(re.sub(r'\\.BillboardComponent_[0-9]+','.BillboardComponent_EDITOR_ID',json.dumps(w['actors'][ap])))
     return w
    V.C.equal(billboard_ids(actual),billboard_ids(study),'Whole study matches with only new editor billboard numeric identifiers normalized');expected=actual
    N.write(H/'inplace-equivalence.json',dict(result='STUDY_EQUIVALENT_EDITOR_BILLBOARD_IDS_ONLY',actors=625,added=420,normalization_scope=s['new'],whole_goal_accepted=False))
'''+save
c=c[:b]+branch+c[b:];f.write_text(c);py_compile.compile(str(f),doraise=True)

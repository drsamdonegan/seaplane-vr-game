from pathlib import Path
H=Path(__file__).parent;OLD=H.with_name('home-lagoon-geology-v001')
for name in ['prepare-runtime.py','finish-delivery.py','select-delivery.py','launch-runtime.ps1','restore-build-logs.ps1','audit-closure.py']:
    text=(OLD/name).read_text(encoding='utf-8')
    text=text.replace('home-lagoon-geology-v001','home-lagoon-geology-v002').replace('aaa201','aaa202').replace('home-lagoon-beauty-2','home-lagoon-beauty-3')
    if name=='select-delivery.py':text=text.replace('home-limestone-beauty-1','home-lagoon-beauty-2')
    if name=='prepare-runtime.py':
        text=text.replace("['home_water','home_garden','home_aerial','home_beach','small_aerial','small_beach']","['home_back','home_entry','home_right_entry','home_beach','small_aerial','small_beach']")
        text=text.replace('after home-lagoon limestone changes','after rear and entrance home-lagoon limestone changes; Beach02A study remains held')
    (H/name).write_text(text,encoding='utf-8')
print('Prepared scoped delivery scripts for home-lagoon-beauty-3.')

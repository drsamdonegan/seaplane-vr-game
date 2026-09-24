from pathlib import Path
H=Path(__file__).parent;P=H.with_name('water-filter-v001');L=H.with_name('look-integration-v001')
motion=(P/'motion.py').read_text().replace('first=[4,150,1.5];last=[8,165,1.5]','first=[76,194,58];last=[70,202,58]').replace('[0,238,10]','[62,222,53]').replace('WATER_FILTER1','CANOPY_VOLUME1').replace('waterline camera motion','canopy camera motion')
(H/'motion.py').write_text(motion)
(H/'capture-motion.py').write_text((P/'capture-motion.py').read_text().replace('WATER_FILTER1','CANOPY_VOLUME1'))
(H/'perf.py').write_text((P/'perf.py').read_text().replace('WATER_FILTER1','CANOPY_VOLUME1').replace('water material binding','canopy leaf material bindings').replace('Baked-water timing','Canopy timing'))
reflection=(L/'reflection.py').read_text().replace("assert s['leaves_selected'] and s.get('leaf_palette')","assert s['selected']=='Crown01'").replace('LOOK_INTEGRATION1','CANOPY_VOLUME1').replace('LookIntegration_OfflineCapture','CanopyVolume_OfflineCapture').replace('RT_LagoonBake08','RT_LagoonBake09').replace("endswith('T_LagoonReflection07.T_LagoonReflection07')","endswith('T_LagoonReflection08.T_LagoonReflection08')").replace("DEST+'/T_LagoonReflection08'","DEST+'/T_LagoonReflection09'").replace('M_WaterLookIntegration01','M_WaterCanopyVolume01').replace('MI_WaterLookIntegration01','MI_WaterCanopyVolume01')
(H/'reflection.py').write_text(reflection)

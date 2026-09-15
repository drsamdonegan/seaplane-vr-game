from pathlib import Path
import importlib.util
P=Path(__file__).resolve().parents[2]/'artifacts/islands/island_02/hero-wall-v001/hero-author.py'
def run():
 s=importlib.util.spec_from_file_location('island02_hero_wall_v1',P);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m.run()

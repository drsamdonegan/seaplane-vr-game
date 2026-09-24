from pathlib import Path
import gzip,json,re,copy
H=Path(__file__).parent
def norm(v):
 if isinstance(v,str):return re.sub(r'0x[0-9A-Fa-f]+','0xPTR',v)
 if isinstance(v,list):return [norm(x) for x in v]
 if isinstance(v,dict):return {k:norm(x) for k,x in v.items()}
 return v
a=json.loads(gzip.decompress((H.with_name('beach-occlusion-v001')/'world-candidate.json.gz').read_bytes()));b=json.loads(gzip.decompress((H/'world-after-combat.json.gz').read_bytes()));an=norm(a);bn=norm(b);diffs=[]
def diff(a,b,p):
 if a==b:return
 if isinstance(a,dict) and isinstance(b,dict):
  for k in a.keys()|b.keys():
   if k not in a:diffs.append(dict(path=p+[k],added=b[k]))
   elif k not in b:diffs.append(dict(path=p+[k],removed=a[k]))
   else:diff(a[k],b[k],p+[k])
 else:diffs.append(dict(path=p,before=a,after=b))
diff(an,bn,[]);(H/'combat-world-differences.json').write_text(json.dumps(diffs,indent=2)+'\n');print(json.dumps(diffs,indent=2))

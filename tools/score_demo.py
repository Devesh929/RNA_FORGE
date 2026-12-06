"""Score the curated demo's short-answer predictions without external services."""
import argparse,csv,re,json,unicodedata
from fractions import Fraction
from pathlib import Path

def norm(x):
    s=unicodedata.normalize('NFKC',str(x)).strip().casefold().replace('−','-')
    s=re.sub(r'^\s*(?:answer\s*:\s*)','',s).strip().rstrip('.')
    s=re.sub(r'^\*\*|\*\*$','',s).strip()
    if re.fullmatch(r'[+-]?\d+(?:\s*/\s*\d+|\.\d+)?',s):
        try:return str(Fraction(s.replace(' ','')))
        except (ValueError,ZeroDivisionError):pass
    m=re.fullmatch(r'\(?\s*(\d+)\s*,\s*(\d+)\s*\)?',s)
    if m:return ','.join(m.groups())
    return ' '.join(s.split())

def load(path):
    with open(path,newline='',encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
    if len({r['id'] for r in rows})!=len(rows):raise ValueError('duplicate IDs: '+str(path))
    return {r['id']:r for r in rows}

def score(key,pred):
    if set(pred)-set(key):raise ValueError('unknown prediction IDs')
    rows=[]
    for k,r in key.items():
        p=pred.get(k,{}).get('prediction','');ok=bool(str(p).strip()) and norm(p)==norm(r['answer'])
        rows.append({'id':k,'family':r.get('family'),'expected':r['answer'],'prediction':p,'correct':ok,'missing':not bool(str(p).strip())})
    return {'total':len(rows),'correct':sum(r['correct'] for r in rows),'missing':sum(r['missing'] for r in rows),'accuracy':sum(r['correct'] for r in rows)/len(rows) if rows else None,'rows':rows}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('key');p.add_argument('predictions');p.add_argument('--out');a=p.parse_args();r=score(load(a.key),load(a.predictions));s=json.dumps(r,indent=2);print(s)
    if a.out:Path(a.out).write_text(s)

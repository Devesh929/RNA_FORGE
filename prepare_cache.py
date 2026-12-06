"""Derive V3.1-format maps from V3.3 source chain and FR3D files, with provenance.
The renderer's SVG is not used to derive pair ground truth.
"""
import csv,io,json,hashlib,zipfile,re,collections as C
from functools import lru_cache
from pathlib import Path
ALLOWED={'AU','UA','GC','CG','GU','UG'}
def build(src,dest):
 with zipfile.ZipFile(src) as z:
  data={n:z.read(n) for n in z.namelist() if not n.endswith('/')}
 derived=[];fail=[]
 for name in sorted(list(data)):
  if not name.endswith('_v33_chain.json'):continue
  m=json.loads(data[name]);pid=m['pdb'];chain=m['chain'];seq=m['sequence'];nums=m['auth_residue_numbers'];cif='sources/'+pid+'.cif';ann='sources/'+pid+'_fr3d.csv';index={v:i+1 for i,v in enumerate(nums)}
  try:
   assert len(seq)==len(nums)==len(index);assert hashlib.sha256(data[cif]).hexdigest()==m['source_sha256']
   rn='sources/'+pid+'_residue_mapping.json';dn='sources/'+pid+'_FR3D_mapping.json'
   if rn not in data:
    data[rn]=json.dumps(dict(auth_chain=chain,auth_residue_numbers=nums,local_sequence=seq,model=1,pdb=pid,source_sha256=m['source_sha256'],derived_from=name)).encode()
   if ann not in data:continue
   pairs=set();excluded=0
   for row in csv.reader(io.StringIO(data[ann].decode())):
    units=[v for v in row if v.upper().startswith(pid.upper()+'|')]
    if len(units)!=2 or not any(v.strip().lower()=='cww' for v in row):continue
    parsed=[]
    for v in units:
     f=v.split('|')
     if len(f)<5 or f[1]!='1' or f[2]!=chain or not re.fullmatch(r'-?\d+',f[4]) or any(f[5:]):break
     p=index.get(int(f[4]));
     if p is None or f[3]!=seq[p-1]:break
     parsed.append(p)
    if len(parsed)==2 and parsed[0]!=parsed[1]:
     a,b=sorted(parsed)
     if seq[a-1]+seq[b-1] in ALLOWED:pairs.add((a,b))
     else:excluded+=1
   if not pairs:continue
   by=C.defaultdict(list)
   for a,b in sorted(pairs):by[a].append(b)
   @lru_cache(None)
   def dp(i,j):
    if i>=j:return ()
    best=dp(i+1,j)
    for k in by[i]:
     if k<=j:
      q=((i,k),)+dp(i+1,k-1)+dp(k+1,j)
      if len(q)>len(best):best=q
    return best
   nested=sorted(dp(1,len(seq)));dp.cache_clear()
   if dn not in data:
    data[dn]=json.dumps(dict(all_mapped_cww=sorted(pairs),displayed_nested_subset=nested,chain=chain,local_to_auth=nums,excluded_noncanonical=excluded,omitted_pairs=sorted(pairs-set(nested)),source=hashlib.sha256(data[ann]).hexdigest(),derived_from=[name,ann])).encode()
   derived.append(pid)
  except Exception as e:fail.append(dict(pdb=pid,reason=str(e) or type(e).__name__))
 data['derived_maps_manifest.json']=json.dumps(dict(derived=derived,failed=fail,method='canonical/wobble cWW mapping plus maximum-cardinality noncrossing matching; same algorithm as V3.3'),indent=2).encode()
 with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
  for n,b in data.items():z.writestr(n,b)
 return derived,fail
if __name__=='__main__':
 import sys
 print(build(sys.argv[1],sys.argv[2]))

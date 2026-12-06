"""Fresh biological variation from actual aligned sequences, plus topology math."""
import collections as C, itertools, hashlib, numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
import scoped as S
import native_pilot as N

def large_worlds(z,limit):
 """Project cached reference pair subset onto other actual SSU alignment members.
 Coordinates are inherited by alignment column; short insertions are interpolated.
 Not a de novo fold or a native curated R2DT diagram. Only visible scoped evidence is certified.
 """
 if not limit:return
 a=N.aln(z,'RF00177_large');d=N.load(z,'sources/RF00177_large_projection.json');w=S.read_world(z,'RF00177_large_RNAplot');row=next(r for r in a if r.id==d['source_member']);ref=str(row.seq).upper().replace('T','U');cols=[i for i,c in enumerate(ref) if c in 'ACGU'];assert ''.join(ref[i] for i in cols)==w['seq'];refidx={c:i for i,c in enumerate(cols)};arr=np.array([list(str(r.seq).upper().replace('T','U')) for r in a]);seen={w['seq']};n=0
 order=sorted(range(len(a)),key=lambda k:sum(c not in refidx and arr[k,c] in 'ACGU' for c in range(len(ref))))
 for k in order:
  raw=arr[k];cc=[i for i,c in enumerate(raw) if c in 'ACGU'];seq=''.join(raw[cc]);index={c:i for i,c in enumerate(cc)};insertions=sum(c not in refidx for c in cc)
  if seq in seen or len(seq)<1200 or insertions>25:continue
  p=sorted((index[cols[i]],index[cols[j]]) for i,j in w['pairs'] if cols[i] in index and cols[j] in index and raw[cols[i]]+raw[cols[j]] in S.ALLOWED)
  if len(p)<250:continue
  xy=np.full((len(seq),2),np.nan)
  for j,c in enumerate(cc):
   if c in refidx:xy[j]=w['xy'][refidx[c]]
  known=np.where(np.isfinite(xy[:,0]))[0];typ=float(np.median(cKDTree(w['xy']).query(w['xy'],k=2)[0][:,1]));typ=max(typ,1.)
  for j in range(len(seq)):
   if np.isfinite(xy[j,0]):continue
   l=known[known<j];r=known[known>j]
   if len(l) and len(r):
    i,h=l[-1],r[0];t=(j-i)/(h-i);v=xy[h]-xy[i];norm=np.linalg.norm(v);perp=np.array([-v[1],v[0]])/max(norm,1e-9);xy[j]=(1-t)*xy[i]+t*xy[h]+perp*typ*(h-i)*.50*np.sin(t*np.pi)
   elif len(l):xy[j]=xy[l[-1]]+np.array([0,typ*(j-l[-1])])
   else:xy[j]=xy[r[0]]-np.array([0,typ*(r[0]-j)])
  ps=set(p);st=[]
  for i,j in p:
   if (i-1,j+1) in ps:continue
   s=[]
   while (i,j) in ps:s.append((i,j));i+=1;j-=1
   if len(s)>=2:st.append(s)
  cov=np.isin(arr[:,cc],list('ACGU')).sum(0);freq=(arr[:,cc]==np.array(list(seq))).sum(0)/np.maximum(cov,1);classes=['missing' if c<20 else 'low' if f<.65 else 'middle' if f<.9 else 'high' for c,f in zip(cov,freq)]
  # Rotate principal axis vertically for a more natural full-page layout; the pair graph is unchanged.
  _,_,vh=np.linalg.svd(xy-xy.mean(0),full_matrices=False);xy=(xy-xy.mean(0))@vh[::-1].T
  wid='RF00177_projection_'+hashlib.sha256(seq.encode()).hexdigest()[:10]
  yield dict(id=wid,seq=seq,xy=xy,pairs=p,stems=st,origin='Rfam reference-pair projection',source_member=a[k].id,source_alignment='RF00177_large',inserted_positions=insertions,conservation_classes=classes)
  seen.add(seq);n+=1
  if n>=limit:return

def top_reference(n,p):
 p=set(p);loops=C.Counter();hair=[];st=[]
 for i,j in sorted(p):
  if (i-1,j+1) in p:continue
  a,b=i,j;k=0
  while (a,b) in p:k+=1;a+=1;b-=1
  st.append(k);a-=1;b+=1
  inside=[(x,y) for x,y in p if a<x<y<b];direct=[(x,y) for x,y in inside if not any(a<u<x<y<v<b for u,v in inside)]
  if not direct:loops['hairpin']+=1;hair.append(b-a-1)
  elif len(direct)>1:loops['junction']+=1
  else:
   x,y=direct[0];l=x-a-1;r=b-y-1
   if l and r:loops['internal']+=1
   elif l or r:loops['bulge']+=1
 return dict(pairs=len(p),hairpin=loops['hairpin'],junction=loops['junction'],internal=loops['internal'],bulge=loops['bulge'],longest=max(st,default=0),largest=max(hair,default=0),stems=len(st))
def top_observed(n,p):
 mate={a:b for i,j in p for a,b in ((i,j),(j,i))};assert len(mate)==2*len(p);out=C.Counter();hs=[];st=[]
 for a,b in p:
  ch=[];gaps=[0];k=a+1
  while k<b:
   if k not in mate:gaps[-1]+=1;k+=1
   else:
    j=mate[k];assert k<j<b;ch.append(j);gaps.append(0);k=j+1
  if not ch:out['hairpin']+=1;hs.append(gaps[0])
  elif len(ch)>1:out['junction']+=1
  elif all(gaps):out['internal']+=1
  elif any(gaps):out['bulge']+=1
  if mate.get(a-1)!=b+1:
   k=0
   while mate.get(a+k)==b-k:k+=1
   st.append(k)
 return dict(pairs=len(p),hairpin=out['hairpin'],junction=out['junction'],internal=out['internal'],bulge=out['bulge'],longest=max(st,default=0),largest=max(hs,default=0),stems=len(st))
TOPO_Q={'pairs':'How many base-pair arcs are shown?','hairpin':'How many hairpin loops are present (a closing pair with no enclosed pair)?','junction':'How many multibranch loops have at least two directly enclosed child helices, excluding the exterior loop?','internal':'How many internal loops have unpaired nucleotides on both sides between successive helices?','bulge':'How many one-sided bulge loops occur between successive helices?','longest':'How many consecutive stacked pairs form the longest uninterrupted stem?','largest':'How many unpaired nucleotides are enclosed by the largest hairpin closing pair?','stems':'How many maximal uninterrupted stacks of at least one displayed pair are present?'}
def topology_tasks(worlds,out,limit):
 n=0
 for w in worlds:
  if n>=limit:break
  seq=w['seq'];p=w['pairs']
  if len(seq)>160 or len(seq)<20 or not p:continue
  name=w['id'].replace('/','_');path=out/(name+'_topology_arcs.png');im=N.store(N.render_arcs(seq,p,'RNA secondary structure | complete displayed nested pair set'),path,'topology_arcs',w['id']);n+=1
  try:
   obs=N.decode_arcs(im);assert obs==p;tick=S.mask(np.asarray(im),N.GRID,0);ys,xs=np.where(tick);row=tick[int(ys.min())+2];idx=np.flatnonzero(row);nn=len(np.split(idx,np.flatnonzero(np.diff(idx)>1)+1));assert nn==len(seq);r=top_reference(len(seq),p);v=top_observed(nn,obs);assert r==v
   # Arc geometry decoder establishes complete pair set; length is recovered from visible ticks.
   for k,q in TOPO_Q.items():N.record(path,'topology_arcs',w['id'],q,r[k],v[k],{'pairs':obs,'sequence_length':nn},k)
   a=np.array(im);a[int(.9*im.height):]=255;N.test('remove topology legend',path,N.check_fail(lambda:N.decode_arcs(Image.fromarray(a))))
   i,j=p[0];x0=85+(i+j)*14;y=int(.83*im.height)-min((j-i)*14*.75,int(.83*im.height)-75);a=np.array(im);x0,y=round(x0),round(y);a[y-10:y+11,x0-10:x0+11]=255;N.test('break topology arc',path,N.check_fail(lambda:N.decode_arcs(Image.fromarray(a))==p))
  except Exception as e:N.REJ.append(dict(image=path.name,reason=str(e) or type(e).__name__))
from PIL import Image

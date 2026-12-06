"""Optional live replay of existing pixel decoders. Inputs are PNG, question contract and public protocol settings only."""
import io,itertools,re,threading
from collections import Counter
from PIL import Image,ImageDraw
import numpy as np
from .data import norm
LOCK=threading.Lock()
SUPPORTED={'scoped_large_rRNA','scoped_cloverleaf','scoped_secondary_structure','conservation','variable','shape','cloverleaf','dotplot','crossing_arcs','topology_arcs','3d_projection','alternative_folds','comparative_arcs'}
def replay(raw,task,config):
 # S and N use mutable palette globals; keep replays serialized within this process.
 with LOCK:
  import scoped as S
  import native_pilot as N
  import extra as E
  import biology as B
  E.P=N
  im=Image.open(io.BytesIO(raw)).convert('RGB');f=task['family'];op=task['operation'];q=task['question']
  if f.startswith('scoped_'):
   master=config['large_resolution'] if f=='scoped_large_rRNA' else config['high_resolution'];assert S.verify_legend(im,master),'Legend does not match current rendering environment'
   ans=S.visual(S.read_groups(im,S.Q[op][1]),op)
  elif f in ('conservation','variable','shape','cloverleaf'):
   target='G' if f=='cloverleaf' else 'H'
   def endpoints(c,t):return sum(k.count(t)*v for k,v in c.items())
   if op=='compare':
    p,o=[endpoints(N.ann_decode(im,g,f),target) for g in ('purple','orange')];assert p!=o,'Ambiguous comparison';ans='purple' if p>o else 'orange'
   else:
    g=re.search(r'(purple|orange) stem',q).group(1);c=N.ann_decode(im,g,f)
    ans={'endpoint_annotation_count':lambda:endpoints(c,target),'both_endpoint_count':lambda:c.get(target*2,0),'pair_count':lambda:sum(c.values()),'missing_count':lambda:endpoints(c,'X'),'mixed_category_count':lambda:c.get('HL',0),'gc_count':lambda:c.get('CG',0)}[op]()
  elif f=='dotplot':
   _,prob,mfe=N.decode_dp(im)
   if op=='mfe_count':ans=len(mfe)
   elif op=='probability_count':
    cut=float(re.search(r'at least ([0-9.]+)',q).group(1).rstrip('.'));assert not any(lo<cut<=hi for lo,hi in prob.values()),'Ambiguous pixel probability';ans=sum(lo>=cut for lo,hi in prob.values())
   elif op=='probability_compare':
    a,b=[tuple(int(x)-1 for x in p) for p in re.findall(r'\((\d+),(\d+)\)',q)];x,y=prob[a],prob[b];assert x[0]>y[1] or y[0]>x[1],'Overlapping intervals';ans=','.join(str(i+1) for i in (a if x[0]>y[1] else b))
   else:raise ValueError('Unsupported operation')
  elif f=='crossing_arcs':
   p=N.decode_arcs(im);cross=lambda a,b:a[0]<b[0]<a[1]<b[1] or b[0]<a[0]<b[1]<a[1]
   ans={'crossing_count':lambda:sum(cross(a,b) for a,b in itertools.combinations(p,2)),'arc_count':lambda:len(p),'crossing_participants':lambda:sum(any(cross(a,b) for b in p) for a in p)}[op]()
  elif f=='topology_arcs':
   p=N.decode_arcs(im);tick=S.mask(np.asarray(im),N.GRID,0);ys,xs=np.where(tick);row=tick[int(ys.min())+2];ix=np.flatnonzero(row);n=len(np.split(ix,np.flatnonzero(np.diff(ix)>1)+1));ans=B.top_observed(n,p)[op]
  elif f=='comparative_arcs':
   pairs,g,_,_=E.decode_alignment(im)
   if op=='arc_count':ans=len(pairs)
   else:
    a,b=[int(i)-1 for i in re.search(r'columns (\d+) and (\d+)',q).groups()];assert (a,b) in pairs;kind='two' if 'two-sided' in q else 'invalid';ans=int(np.count_nonzero((g[:,a]==kind)&(g[:,b]==kind)))
  elif f=='3d_projection':
   obs=E.decode_markers(im)
   if op=='projected_order':ans=max(obs,key=lambda k:obs[k][0 if 'rightmost' in q else 1])
   else:
    origin=re.search(r'closest to ([A-D])',q).group(1);ans=min((k for k in obs if k!=origin),key=lambda k:sum((obs[k]-obs[origin])**2))
  elif f=='alternative_folds':
   w,H=im.size;h=H//2;assert H==2*h;a=im.crop((0,0,w,h));b=im.crop((0,h,w,H))
   for part,title in [(a,'A | minimum-free-energy prediction'),(b,'B | alternative predicted fold')]:
    ref=Image.new('RGB',part.size,N.WHITE);ImageDraw.Draw(ref).text((40,20),title,font=N.font(w*.021,True),fill=N.INK);assert np.array_equal(np.asarray(part)[:max(70,round(w*.055)),:w],np.asarray(ref)[:max(70,round(w*.055)),:w]),'Fold title mismatch'
   x=set(N.decode_arcs(a));y=set(N.decode_arcs(b));ans={'common_pairs':lambda:len(x&y),'lost_pairs':lambda:len(x-y),'gained_pairs':lambda:len(y-x),'pair_distance':lambda:len(x^y)}[op]()
  else:raise ValueError('Replay not exposed for this protocol')
  return str(ans)

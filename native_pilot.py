"""Native-style RNA pilot; questions only accepted after saved-PNG evidence recovery.
Input: V3.3 source archive or the compact native inputs archive. No network needed.
"""
import argparse, collections as C, hashlib, itertools, json, math, zipfile, io, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw
from Bio import AlignIO
from scipy.spatial import cKDTree
import scoped as S
WHITE=(255,255,255); INK=(25,33,40); GRAY=(105,114,122)
ANNOT={'low':(213,48,48),'middle':(245,172,24),'high':(21,155,82),'missing':(180,187,193)}
def ann_palette(kind):
 return BASE if kind=='cloverleaf' else ({**ANNOT,'low':ANNOT['high'],'high':ANNOT['low']} if kind=='shape' else ({'low':(214,227,235),'middle':(123,170,194),'high':(212,35,65),'missing':(150,158,166)} if kind=='variable' else ANNOT))
REG={'purple':(115,38,165),'orange':(181,69,12)}
BASE={'A':(255,202,45),'C':(71,170,255),'G':(65,205,110),'U':(255,119,164)}
ALLOWED={'AU','UA','GC','CG','GU','UG'}
Q=[]; TEST=[]; REJ=[]; ASSETS=[]; INPUTS=set()

def load(z,n): INPUTS.add(n); return json.loads(z.read(n))
def read(z,n): INPUTS.add(n); return z.read(n)
def aln(z,n):return AlignIO.read(io.StringIO(read(z,'sources/'+n+'.sto').decode()),'stockholm')
def font(n,b=False):return S.font(n,b)
def text_color(c):return INK if .2126*c[0]+.7152*c[1]+.0722*c[2]>145 else WHITE
def record(path,family,world,question,ref,vis,evidence,op):
 if ref!=vis:raise ValueError('answer mismatch')
 Q.append(dict(image=path.name,family=family,world=world,question=question,answer=str(ref),pixel_answer=str(vis),operation=op,evidence=evidence,image_sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
def test(name,path,ok):TEST.append(dict(test=name,image=path.name,passed=bool(ok)))
def check_fail(f):
 try:return not bool(f())
 except Exception:return True
def store(im,path,family,world):
 im.save(path); ASSETS.append(dict(image=path.name,family=family,world=world,width=im.width,height=im.height));return Image.open(path).convert('RGB')
def wuss(s):
 st={c:[] for c in '(<[{ABCDEFGHIJKLMNOPQRSTUVWXYZ'}; cl=dict(zip(')>]}','(<[{'));cl.update({c.lower():c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'});p=[]
 for i,c in enumerate(s):
  if c in st:st[c].append(i)
  elif c in cl:p.append((st[cl[c]].pop(),i))
  elif c.isalpha():raise ValueError('unsupported WUSS character')
 assert not any(st.values());return sorted(p)
def legend_ann(im,kind):
 d=ImageDraw.Draw(im);W,H=im.size; y=.923*H;r=.008*W
 if kind=='shape': labels=['rho < 0.3','0.3 <= rho < 1','rho >= 1','Not measured']
 elif kind=='variable':labels=['Identity >=90%','65% to <90%','Variable (<65%)','Coverage <20']
 elif kind=='conservation':labels=['Identity <65%','65% to <90%','Identity >=90%','Coverage <20']
 else:labels=list(BASE)
 pal=ann_palette(kind)
 for k,(c,l) in enumerate(zip(pal.values(),labels)):
  x=(.055+.235*k)*W;d.ellipse((x-r,y-r,x+r,y+r),fill=c);d.text((x+1.7*r,y),l,font=font(.015*W,True),fill=INK,anchor='lm')
 for k,(g,c) in enumerate(REG.items()):
  x=(.055+.23*k)*W;yy=.955*H;d.line((x,yy,x+.028*W,yy),fill=c,width=max(4,int(W*.003)));d.text((x+.039*W,yy),g+' stem',font=font(.015*W,True),anchor='lm',fill=INK)
 d.text((.055*W,.98*H),'Colored links mark complete selected stacks. Gray links = other pairs. No inferred hidden values.',font=font(.0125*W),fill=INK,anchor='lm')

def legend_match(im,fn):
 # Visible fixed protocol legend; no molecular facts used in check.
 ref=Image.new('RGB',im.size,WHITE);fn(ref);y=int(.9*im.height);a=np.array(im)[y:];b=np.array(ref)[y:];return np.array_equal(a,b)

def make_ann(w,groups,classes,kind,size,r):
 im=Image.new('RGB',(size,size),WHITE);d=ImageDraw.Draw(im);W=size
 title={'shape':'SHAPE-Seq reactivity on predicted RNA fold','variable':'Small-subunit rRNA | variable nucleotide sites','conservation':'Small-subunit rRNA | sequence identity','cloverleaf':'tRNA | Rfam consensus cloverleaf projection'}[kind]
 d.text((.045*W,.025*W),title,font=font(.024*W,True),fill=INK)
 d.text((.045*W,.06*W),f"{len(w['seq'])} nt  |  {w['id']}  |  {w['origin']}",font=font(.0125*W),fill=GRAY)
 xy=S.fit(w['xy'],(.055*W,.105*W,.945*W,.865*W));ps={p:g for g,st in groups.items() for p in st};nodes={i:g for p,g in ps.items() for i in p};pal=ann_palette(kind)
 # Use full scientific layout, not a crop or table. Saturated marks across molecule.
 for i in range(len(xy)-1):d.line((S.pt(xy[i]),S.pt(xy[i+1])),fill=(75,83,92),width=max(2,round(r*.25)))
 for a,b in w['pairs']:
  if (a,b) not in ps:d.line((S.pt(xy[a]),S.pt(xy[b])),fill=(99,110,120),width=max(2,round(r*.38)))
 for i,(x,y) in enumerate(xy):
  if i in nodes:continue
  rr=max(3,round(r*.86));col=pal[classes[i]]
  d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=col,outline=GRAY,width=1)
  if rr>=5:d.text((x,y),w['seq'][i],font=font(rr*1.35,True),fill=text_color(col),anchor='mm')
 for (a,b),g in ps.items():d.line((S.pt(xy[a]),S.pt(xy[b])),fill=REG[g],width=max(3,round(r*.55)))
 for i,g in nodes.items():
  x,y=xy[i];col=pal[classes[i]];d.ellipse((x-r,y-r,x+r,y+r),fill=col,outline=REG[g],width=max(3,round(r*.25)));d.text((x,y),w['seq'][i],font=font(r*1.1,True),fill=text_color(col),anchor='mm')
 legend_ann(im,kind);return im

def ann_decode(im,g,kind):
 # Same generic connected-component algorithm as V3.5, new annotation alphabet.
 # Only the image, legend protocol and requested named scope are passed.
 oldb,oldr=S.BASE,S.REG;S.BASE=ann_palette(kind);S.REG=REG
 try:
  # annotation classes are single characters for the pair multiset decoder.
  if kind!='cloverleaf':S.BASE={k[0].upper() if k!='missing' else 'X':v for k,v in ann_palette(kind).items()}
  if not legend_match(im,lambda i:legend_ann(i,kind)):raise ValueError('legend mismatch')
  return S.read_groups(im,(g,))[g]
 finally:S.BASE,S.REG=oldb,oldr

def ann_tasks(path,im,w,groups,classes,kind):
 ref={};obs={}; enc=lambda x:x if kind=='cloverleaf' else ('X' if x=='missing' else x[0].upper())
 for g,st in groups.items():
  r=C.Counter(''.join(sorted(enc(classes[a])+enc(classes[b]))) for a,b in st);ref[g]=r
  try:
   o=ann_decode(im,g,kind)
   if o!=r:raise ValueError(f'pair evidence mismatch: {o} != {r}')
   obs[g]=o
  except Exception as e:REJ.append(dict(image=path.name,scope=g,reason=str(e)));continue
  target='G' if kind=='cloverleaf' else 'H';label='G nucleotides' if kind=='cloverleaf' else ('high-reactivity nucleotides' if kind=='shape' else ('variable nucleotides' if kind=='variable' else 'high-identity nucleotides'))
  # reference counts directly over source index list, visual counts over recovered multiset
  n=sum(enc(classes[i])==target for p in st for i in p);v=sum(k.count(target)*c for k,c in o.items());record(path,kind,w['id'],f'How many {label} are endpoints of the {g} stem pairing links?',n,v,dict(o),'endpoint_annotation_count')
  n=sum(enc(classes[a])==target and enc(classes[b])==target for a,b in st);v=o.get(target*2,0);record(path,kind,w['id'],f'How many pairs in the {g} stem have {label} at both endpoints?',n,v,dict(o),'both_endpoint_count')
  n=len(st);v=sum(o.values());record(path,kind,w['id'],f'How many displayed pairs form the {g} stem?',n,v,dict(o),'pair_count')
  if kind!='cloverleaf':
   n=sum(enc(classes[i])=='X' for p in st for i in p);v=sum(k.count('X')*c for k,c in o.items());record(path,kind,w['id'],f'How many endpoints of the {g} stem are in the missing/low-coverage category of the legend?',n,v,dict(o),'missing_count')
   # High/low pair endpoints, exact category combinations, not physical reactivity inference.
   n=sum({enc(classes[a]),enc(classes[b])}=={'H','L'} for a,b in st);v=o.get('HL',0);record(path,kind,w['id'],f'How many pairs in the {g} stem join one nucleotide in the first legend category and one in the third legend category?',n,v,dict(o),'mixed_category_count')
  else:
   n=sum(w['seq'][a]+w['seq'][b] in ('GC','CG') for a,b in st);record(path,kind,w['id'],f'How many G–C or C–G pairs form the {g} stem?',n,o.get('CG',0),dict(o),'gc_count')
  a=np.array(im);roi=a[int(.12*im.height):int(.865*im.height)];roi[S.mask(roi,REG[g],30)>0]=WHITE;bad=Image.fromarray(a)
  test('erase scoped pairing connections',path,check_fail(lambda:ann_decode(bad,g,kind)==r))
  # Controlled color intervention on one endpoint in the rendered scope.
  xy=S.fit(w['xy'],(.055*im.width,.105*im.width,.945*im.width,.865*im.width));i=st[0][0];x,y=map(round,xy[i]);pal=ann_palette(kind);old=pal[classes[i]];new=next(v for k,v in pal.items() if k!=classes[i]);a=np.array(im);rr=max(6,int(im.width*.02));tile=a[max(0,y-rr):y+rr+1,max(0,x-rr):x+rr+1];tile[np.all(tile==old,axis=2)]=new;test('change endpoint annotation',path,check_fail(lambda:ann_decode(Image.fromarray(a),g,kind)==r))
 if len(obs)==2:
  # exact compare using integer cross multiplication via independent evidence counts.
  r=[sum(enc(classes[i])==target for p in groups[g] for i in p) for g in REG];v=[sum(k.count(target)*c for k,c in obs[g].items()) for g in REG];
  if r[0]!=r[1]:record(path,kind,w['id'],f'Which stem contains more {label}, purple or orange?',list(REG)[int(r[1]>r[0])],list(REG)[int(v[1]>v[0])],{g:dict(c) for g,c in obs.items()},'compare')
 a=np.array(im);a[int(.9*im.height):]=255;test('erase legend',path,not legend_match(Image.fromarray(a),lambda i:legend_ann(i,kind)))

def clover_worlds(z,limit):
 a=aln(z,'RF00005');p=wuss(a.column_annotations['secondary_structure']);seen=set();count=0
 for row in a:
  raw=str(row.seq).upper().replace('T','U');cols=[j for j,b in enumerate(raw) if b in 'ACGU'];idx={j:i for i,j in enumerate(cols)};seq=''.join(raw[j] for j in cols)
  pairs={(idx[i],idx[j]) for i,j in p if i in idx and j in idx and raw[i]+raw[j] in ALLOWED};st=[]
  for i,j in sorted(pairs):
   if (i-1,j+1) in pairs:continue
   k=0
   while (i+k,j-k) in pairs:k+=1
   st.append([(i+t,j-t) for t in range(k)])
  if len(st)!=4 or min(map(len,st))<3 or seq in seen:continue
  if not (st[0][-1][0]<st[1][0][0]<st[1][0][1]<st[2][0][0]<st[2][0][1]<st[3][0][0]<st[3][0][1]<st[0][-1][1]):continue
  # Four projected stacks on conventional cloverleaf axes. Three hairpin arms and acceptor stem.
  xy=np.full((len(seq),2),np.nan);axes=[(0,-1),(-1,0),(0,1),(1,0)]
  for q,(stack,axis) in enumerate(zip(st,axes)):
   u=np.array(axis,float);v=np.array([-u[1],u[0]])*(-1 if q else 1);k=len(stack)
   for t,(i,j) in enumerate(stack):
    dist=3+(k-1-t if q==0 else t)*1.05
    xy[i]=u*dist-v*.82;xy[j]=u*dist+v*.82
   if q!=0:
    i,j=stack[-1];m=j-i-1;R=max(.82,(m+1)*.31);center=u*(3+(k-1)*1.05+R*.55)
    for t in range(1,m+1):
     ang=-math.pi/2+math.pi*t/(m+1);xy[i+t]=center+u*(R*math.cos(ang))+v*(R*math.sin(ang))
  known=np.flatnonzero(np.isfinite(xy[:,0]));
  # Space each unpaired connector along a curve, rather than piling bases on a short line.
  for l,r in zip(known[:-1],known[1:]):
   if r-l<=1:continue
   a0,b0=xy[l],xy[r];v=b0-a0;L=np.linalg.norm(v);perp=np.array([-v[1],v[0]])/max(L,1e-9)
   if np.dot(perp,(a0+b0)/2)<0:perp=-perp
   t=np.linspace(0,1,401);amp=max(0.,(r-l)*.58-L*.38);best=None
   existing=xy[np.isfinite(xy[:,0])]
   for sign in (1,-1):
    for scale in (1,1.5,2,3):
     curve=a0[None,:]+t[:,None]*v[None,:]+sign*amp*scale*np.sin(np.pi*t)[:,None]*perp[None,:];dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(curve,axis=0),axis=1))];ss=np.linspace(0,dist[-1],r-l+1)[1:-1];nodes=np.column_stack([np.interp(ss,dist,curve[:,k]) for k in (0,1)]);score=float(cKDTree(np.vstack([existing,nodes])).query(nodes,k=2)[0][:,1].min());rank=(min(score,.8),-amp*scale,sign)
     if best is None or rank>best[0]:best=(rank,nodes)
   xy[l+1:r]=best[1]
  for i in range(known[0]):xy[i]=xy[known[0]]-np.array([0,.95])*(known[0]-i)
  for i in range(known[-1]+1,len(xy)):xy[i]=xy[known[-1]]-np.array([0,.95])*(i-known[-1])
  seen.add(seq);count+=1;yield dict(id=row.id,seq=seq,xy=xy,pairs=sorted(pairs),stems=st,origin='Rfam consensus projection; custom cloverleaf layout')
  if count>=limit:return

# Matrix decoder uses visible tick marks, not sequence or probability array.
GRID=(26,103,156)
def dp_geometry(im):
 a=np.asarray(im);m=S.mask(a,GRID,0);ys,xs=np.where(m>0)
 if len(xs)<100:raise ValueError('axis markers absent')
 # Top and left coordinate calibration ticks. Separate from square marks.
 y0=int(ys.min());x0=int(xs.min());W=im.width;H=im.height
 row=m[y0+3];col=m[:,x0+3];
 def centers(v):
  ids=np.flatnonzero(v);spl=np.split(ids,np.flatnonzero(np.diff(ids)>1)+1);return np.array([int(np.mean(t)) for t in spl if len(t)>0])
 xx=centers(row);yy=centers(col)
 if len(xx)<10 or len(xx)!=len(yy):raise ValueError('tick count mismatch')
 dx=np.diff(xx);dy=np.diff(yy)
 if np.ptp(dx)>1 or np.ptp(dy)>1 or abs(np.median(dx)-np.median(dy))>1:raise ValueError('nonuniform axis')
 return xx,yy,int(np.median(dx))
def dp_legend(im):
 d=ImageDraw.Draw(im);W,H=im.size;d.text((.055*W,.928*H),'Upper: p = square area / full MFE-square area (p < 0.02 omitted).',font=font(.018*W,True),fill=INK)
 d.text((.055*W,.96*H),'Lower triangle: filled squares indicate MFE base pairs. Numbering starts at 1.',font=font(.016*W),fill=INK)
def render_dp(seq,p,pairs):
 n=len(seq);step=max(20,2400//n);W=n*step+290;H=n*step+520;im=Image.new('RGB',(W,H),WHITE);d=ImageDraw.Draw(im);x0=145;y0=145;xs=x0+np.arange(n)*step;ys=y0+np.arange(n)*step
 d.text((36,12),'RNA folding ensemble | probability dot plot',font=font(W*.015,True),fill=INK)
 for i,(x,y) in enumerate(zip(xs,ys)):
  d.rectangle((x-2,65,x+2,73),fill=GRID);d.rectangle((65,y-2,73,y+2),fill=GRID)
  if i%5==0 or i==n-1:
   d.text((x,91),str(i+1),font=font(max(11,step*.48)),fill=INK,anchor='mm');d.text((93,y),str(i+1),font=font(max(11,step*.48)),fill=INK,anchor='rm')
  d.text((x,ys[-1]+step*.9),seq[i],font=font(step*.6,True),fill=INK,anchor='mm');d.text((xs[-1]+step*.8,y),seq[i],font=font(step*.6,True),fill=INK,anchor='mm')
 for i,x in enumerate(xs):
  if i%5==0:d.line((x,ys[0]-step/2,x,ys[-1]+step/2),fill=(225,230,235),width=1);d.line((xs[0]-step/2,ys[i],xs[-1]+step/2,ys[i]),fill=(225,230,235),width=1)
 d.line((xs[0]-step/2,ys[0]-step/2,xs[-1]+step/2,ys[-1]+step/2),fill=(110,110,110),width=2)
 for i,j in itertools.combinations(range(n),2):
  if p[i+1,j+1]>=.02:
   k=max(1,round(round(step*.92)*math.sqrt(p[i+1,j+1])));x,y=xs[j],ys[i];d.rectangle((x-k//2,y-k//2,x-k//2+k-1,y-k//2+k-1),fill=INK)
 for i,j in pairs:
  x,y=xs[i],ys[j];k=round(step*.92);d.rectangle((x-k//2,y-k//2,x-k//2+k-1,y-k//2+k-1),fill=INK)
 # Footer is outside grid even for large n.
 dp_legend(im);return im

def decode_dp(im):
 if not legend_match(im,dp_legend):raise ValueError('legend mismatch')
 xx,yy,step=dp_geometry(im);n=len(xx);a=np.asarray(im);d=S.mask(a,INK,0);prob={};mfe=set();eps=.51/round(step*.92)
 # Verify printed index labels at the calibrated locations (fixed font convention).
 ref=Image.new('RGB',im.size,WHITE);dr=ImageDraw.Draw(ref)
 for i,(x,y) in enumerate(zip(xx,yy)):
  if i%5==0 or i==n-1:
   dr.text((x,91),str(i+1),font=font(max(11,step*.48)),fill=INK,anchor='mm');dr.text((93,y),str(i+1),font=font(max(11,step*.48)),fill=INK,anchor='rm')
 b=np.asarray(ref)
 if not np.array_equal(S.mask(a[80:103,110:xx[-1]+20],INK,0),S.mask(b[80:103,110:xx[-1]+20],INK,0)):raise ValueError('top index label mismatch')
 if not np.array_equal(S.mask(a[110:yy[-1]+20,77:105],INK,0),S.mask(b[110:yy[-1]+20,77:105],INK,0)):raise ValueError('left index label mismatch')
 for i,j in itertools.combinations(range(n),2):
  def read_square(x,y):
   r=step//2;tile=d[y-r:y+r+1,x-r:x+r+1];k=int(np.count_nonzero(tile));
   if k==0:return 0
   ys,xs=np.where(tile);w=np.ptp(xs)+1;h=np.ptp(ys)+1
   if w!=h or w*h!=k or abs(xs.mean()-r)>.6 or abs(ys.mean()-r)>.6:raise ValueError('invalid probability mark')
   return w
  k=read_square(xx[j],yy[i]);q=k/round(step*.92);prob[(i,j)]=(max(0,q-eps)**2,min(1,(q+eps)**2)) if k else (0,.02)
  k=read_square(xx[i],yy[j]);
  if k:
   if abs(k-round(step*.92))>0:raise ValueError('MFE mark invalid')
   mfe.add((i,j))
 return n,prob,mfe

def dp_tasks(z,out,limit):
 names=sorted(n for n in z.namelist() if n.endswith('_bpp.npy') and n.startswith('sources/'));picked=[]
 for n in names:
  base=n[8:-8];d=load(z,'sources/'+base+'_fold.json');seq=d['sequence'];p=np.load(io.BytesIO(read(z,n)),allow_pickle=False);pairs=set(S.dbpairs(d['dot_bracket']));
  if p.shape!=(len(seq)+1,len(seq)+1) or not np.all(np.isfinite(p)):continue
  if base.split('_')[0] in [k.split('_')[0] for k in picked] and len(picked)<4:continue
  path=out/(base+'_dotplot.png');im=store(render_dp(seq,p,pairs),path,'dotplot',base)
  try:
   N,obs,mfe=decode_dp(im);assert N==len(seq) and mfe==pairs
   assert all(lo-1e-8<=p[i+1,j+1]<=hi+1e-8 for (i,j),(lo,hi) in obs.items())
  except Exception as e:REJ.append(dict(image=path.name,reason=str(e) or type(e).__name__));continue
  record(path,'dotplot',base,'How many minimum-free-energy base pairs are marked in the lower triangle?',len(pairs),len(mfe),{'mfe_pairs':sorted(mfe)},'mfe_count')
  for cut in (.25,.5,.75):
   if any(lo<cut<=hi for lo,hi in obs.values()):continue
   r=int(sum(p[i+1,j+1]>=cut for i,j in obs));v=sum(lo>=cut for lo,hi in obs.values());record(path,'dotplot',base,f'How many upper-triangle pairs have probability at least {cut}?',r,v,{'threshold':cut},'probability_count')
  cand=sorted(obs,key=lambda ij:p[ij[0]+1,ij[1]+1],reverse=True);a=cand[0]
  for b in cand[1:]:
   if obs[a][0]>obs[b][1] and b in pairs:
    q=f'Which pair has greater predicted pairing probability: ({a[0]+1},{a[1]+1}) or ({b[0]+1},{b[1]+1})?';win=a if obs[a][0]>obs[b][1] else b;record(path,'dotplot',base,q,f'{a[0]+1},{a[1]+1}',f'{win[0]+1},{win[1]+1}',{'first_interval':obs[a],'second_interval':obs[b]},'probability_compare');break
  aa=np.array(im);aa[int(.9*im.height):]=255;test('erase dotplot legend',path,check_fail(lambda:decode_dp(Image.fromarray(aa))))
  xx,yy,step=dp_geometry(im);i,j=next(iter(pairs));aa=np.array(im);r=step//2;aa[yy[j]-r:yy[j]+r+1,xx[i]-r:xx[i]+r+1]=255;test('remove MFE pair',path,check_fail(lambda:decode_dp(Image.fromarray(aa))[2]==pairs))
  picked.append(base)
  if len(picked)>=limit:break

# Pseudoknot/tertiary cWW crossing arcs: one visible arc per annotated pair.
ARC=(26,126,93)
def arc_legend(im):
 d=ImageDraw.Draw(im);W,H=im.size;d.text((.05*W,.935*H),'Green arcs = displayed base pairs. Crossing means interleaved endpoints in sequence order.',font=font(.018*W,True),fill=INK)
 d.text((.05*W,.965*H),'Only the shown pair set is scored; crossings are not spatial intersections in 3D.',font=font(.016*W),fill=INK)
def render_arcs(seq,pairs,title):
 n=len(seq);step=28;W=(n-1)*step+170;H=int(W*.47)+160;im=Image.new('RGB',(W,H),WHITE);d=ImageDraw.Draw(im);x=85+np.arange(n)*step;y=int(.83*H)
 d.text((40,20),title,font=font(W*.021,True),fill=INK)
 for a,b in pairs:
  rad=(x[b]-x[a])/2;cx=(x[b]+x[a])/2;h=min(rad*.75,y-75);t=np.linspace(0,np.pi,max(60,int(rad*3)));pts=[(float(cx-rad*np.cos(u)),float(y-h*np.sin(u))) for u in t];d.line(pts,fill=ARC,width=3)
 for i,xx in enumerate(x):
  d.rectangle((xx-2,y+8,xx+2,y+14),fill=GRID);d.text((xx,y+24),seq[i],font=font(step*.69,True),fill=INK,anchor='mm');
  if i%5==0 or i==n-1:d.text((xx,y+46),str(i+1),font=font(step*.47),fill=INK,anchor='mm')
 arc_legend(im);return im

def decode_arcs(im):
 if not legend_match(im,arc_legend):raise ValueError('arc legend mismatch')
 a=np.asarray(im);ticks=S.mask(a,GRID,0);yy,xx=np.where(ticks);y=int(yy.min())-8;row=ticks[y+10];idx=np.flatnonzero(row);parts=np.split(idx,np.flatnonzero(np.diff(idx)>1)+1);x=np.array([round(np.mean(p)) for p in parts if len(p)]);assert len(x)>10 and np.ptp(np.diff(x))==0
 m=S.mask(a,ARC,0);m=cv2.dilate(m,np.ones((3,3),np.uint8));p=[]
 # endpoints and curves are recovered solely from visible calibrated baseline and arc ink.
 ends=[i for i,xx in enumerate(x) if np.count_nonzero(m[y-5:y+1,xx-2:xx+3])>=3]
 for i,j in itertools.combinations(ends,2):
  rad=(x[j]-x[i])/2;cx=(x[j]+x[i])/2;h=min(rad*.75,y-75);t=np.linspace(.025,np.pi-.025,max(40,int(rad)));xs=np.rint(cx-rad*np.cos(t)).astype(int);ys=np.rint(y-h*np.sin(t)).astype(int)
  if np.mean(m[ys,xs]>0)>.985:p.append((i,j))
 # Check no unexplained arc ink and no unmatched endpoints. Multiple contacts allowed.
 if set(ends)!={i for ij in p for i in ij}:raise ValueError('unmatched arc endpoint')
 recovered=render_arcs('A'*len(x),p,'');rm=S.mask(np.asarray(recovered),ARC,0);actual=S.mask(a,ARC,0)
 if rm.shape!=actual.shape or np.count_nonzero(actual & ~cv2.dilate(rm,np.ones((3,3),np.uint8)))>5 or np.count_nonzero(rm & ~cv2.dilate(actual,np.ones((3,3),np.uint8)))>5:raise ValueError('unexplained or incomplete curve')
 return p

def crossing_count(p):return sum(a<c<b<d or c<a<d<b for (a,b),(c,d) in itertools.combinations(p,2))
def arc_tasks(z,out):
 for pid in ('3SKI','6P2H'):
  d=load(z,'sources/'+pid+'_FR3D_mapping.json');seq=load(z,'sources/'+pid+'_residue_mapping.json')['local_sequence'];pairs=sorted(set((i-1,j-1) for i,j in d['all_mapped_cww']));path=out/(pid+'_crossing_arcs.png');im=store(render_arcs(seq,pairs,pid+' | FR3D mapped cWW base pairs'),path,'crossing_arcs',pid)
  try:
   obs=decode_arcs(im);assert obs==pairs
  except Exception as e:REJ.append(dict(image=path.name,reason=str(e) or type(e).__name__));continue
  # independent crossing count via sorted endpoints and vectorized inequality.
  q=np.array(obs);m=(q[:,0,None]<q[None,:,0])&(q[None,:,0]<q[:,1,None])&(q[:,1,None]<q[None,:,1]);v=int(m.sum());r=crossing_count(pairs)
  record(path,'crossing_arcs',pid,'How many unordered pairs of displayed arcs have interleaved sequence endpoints?',r,v,{'pairs':obs},'crossing_count')
  record(path,'crossing_arcs',pid,'How many base-pair arcs are displayed?',len(pairs),len(obs),{'pairs':obs},'arc_count')
  ref=sum(any(a<c<b<d or c<a<d<b for c,d in pairs) for a,b in pairs);vis=int(np.count_nonzero((m|m.T).any(1)));record(path,'crossing_arcs',pid,'How many displayed base pairs cross at least one other pair in sequence order?',ref,vis,{'pairs':obs},'crossing_participants')
  a=np.array(im);a[int(.9*im.height):]=255;test('erase arc legend',path,check_fail(lambda:decode_arcs(Image.fromarray(a))))
  # remove one arc at its apex, away from baseline; decoder must reject or return different graph
  i,j=pairs[0];x0=85+(i+j)*14;y=int(.83*im.height)-min((j-i)*14*.75,int(.83*im.height)-75);a=np.array(im);x0,y=round(x0),round(y);a[y-10:y+11,x0-10:x0+11]=255;test('break an arc',path,check_fail(lambda:decode_arcs(Image.fromarray(a))==pairs))

def run(args):
 z=zipfile.ZipFile(args.input);out=Path(args.out);images=out/'images';images.mkdir(parents=True,exist_ok=True)
 worlds=[]
 for name in ['RF00177_large_RNAplot','SRP_65_V33','SRP_80_V33','SRP_95_V33','SRP_110_V33','SRP_125_V33']:
  try:
   w=S.read_world(z,name);INPUTS.update(['native/'+name+'.svg','sources/'+('RF00177_large_projection' if name.startswith('RF') else name.replace('_V33','')+'_mapped')+'.json']);worlds.append(w)
  except Exception as e:REJ.append(dict(world=name,reason=str(e)))
 for w in worlds:
  if w['id'].startswith('RF'):
   d=load(z,'sources/RF00177_large_projection.json');a=aln(z,'RF00177_large');row=next(r for r in a if r.id==d['source_member']);raw=str(row.seq).upper().replace('T','U');cols=[i for i,c in enumerate(raw) if c in 'ACGU'];assert ''.join(raw[i] for i in cols)==w['seq'];arr=np.array([list(str(r.seq).upper().replace('T','U')) for r in a]);cov=np.isin(arr[:,cols],list('ACGU')).sum(0);p=(arr[:,cols]==np.array(list(w['seq']))).sum(0)/np.maximum(cov,1);classes=['missing' if c<20 else 'low' if v<.65 else 'middle' if v<.9 else 'high' for c,v in zip(cov,p)];kind='conservation';size=4200
  else:
   d=load(z,'sources/'+w['id'].replace('_V33','')+'_mapped.json');classes=['missing' if str(i+1) not in d['values'] else 'low' if d['values'][str(i+1)]<.3 else 'middle' if d['values'][str(i+1)]<1 else 'high' for i in range(len(w['seq']))];kind='shape';size=1800
  # Shape colors order: low red is unconventional; use green low, orange middle, red high below.
  try:
   groups,r=S.choose(w,size);path=images/(w['id']+'_'+kind+'.png');im=store(make_ann(w,groups,classes,kind,size,r),path,kind,w['id']);ann_tasks(path,im,w,groups,classes,kind)
   if kind=='conservation':
    vc=[{'low':'high','middle':'middle','high':'low','missing':'missing'}[c] for c in classes];vp=images/(w['id']+'_variable.png');vi=store(make_ann(w,groups,vc,'variable',size,r),vp,'variable',w['id']);ann_tasks(vp,vi,w,groups,vc,'variable')
  except Exception as e:REJ.append(dict(world=w['id'],reason=str(e) or type(e).__name__))
  print('annotation',w['id'],len(Q),flush=True)
 for w in clover_worlds(z,args.clovers):
  try:
   groups,r=S.choose(w,1800);path=images/('clover_'+str(len(ASSETS))+'.png');im=store(make_ann(w,groups,list(w['seq']),'cloverleaf',1800,r),path,'cloverleaf',w['id']);ann_tasks(path,im,w,groups,list(w['seq']),'cloverleaf')
  except Exception as e:REJ.append(dict(world=w['id'],reason=str(e) or type(e).__name__))
  print('cloverleaf',w['id'],len(Q),flush=True)
 dp_tasks(z,images,args.dotplots);print('dotplots',len(Q),flush=True);arc_tasks(z,images);print('arcs',len(Q),flush=True)
 import extra;extra.P=sys.modules[__name__];extra.alignment_tasks(z,images);print('comparative arcs',len(Q),flush=True);extra.molecular_tasks(z,images);print('3D',len(Q),flush=True);extra.contact_tasks(z,images);print('contacts',len(Q),flush=True);extra.alternative_tasks(z,images);print('alternatives',len(Q),flush=True)
 (out/'report.json').write_text(json.dumps(dict(assets=ASSETS,tasks=Q,tests=TEST,rejections=REJ,input_members=sorted(INPUTS)),indent=2));print('DONE',len(ASSETS),len(Q),sum(t['passed'] for t in TEST),len(TEST),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--input',default='rnaforge_v33_20261206_122317_455687.zip');p.add_argument('--out',default='native_pilot');p.add_argument('--clovers',type=int,default=6);p.add_argument('--dotplots',type=int,default=8);run(p.parse_args())

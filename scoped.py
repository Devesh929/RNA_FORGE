"""Scoped scientific RNA visual verification pilot (not a full release)."""
import argparse, collections as C, hashlib, itertools, json, math, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
from fractions import Fraction
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import cKDTree
from matplotlib import font_manager
BASE={'A':(255,202,45),'C':(71,170,255),'G':(65,205,110),'U':(255,119,164)}
REG={'purple':(104,37,160),'orange':(200,75,12)}
INK=(24,30,38); BACK=(93,102,112); PAIR=(155,166,177); WHITE=(255,255,255)
FONT=font_manager.findfont('DejaVu Sans'); BOLD=font_manager.findfont(font_manager.FontProperties(family='DejaVu Sans',weight='bold'))
ALLOWED={'AU','UA','GC','CG','GU','UG'}; NS='{http://www.w3.org/2000/svg}'
def font(n,b=False):return ImageFont.truetype(BOLD if b else FONT,max(1,round(n)))
def dbpairs(s):
 st=[];p=[]
 for i,c in enumerate(s):
  if c=='(':st.append(i)
  elif c==')':p.append((st.pop(),i))
  elif c!='.':raise ValueError('unsupported pair notation')
 assert not st;return sorted(p)
def read_world(z,n):
 root=ET.fromstring(z.read('native/'+n+'.svg'));els=[e for e in root.iter(NS+'text') if e.get('class')=='nucleotide'];seq=''.join(e.text.strip() for e in els);xy=np.array([[float(e.get('x')),float(e.get('y'))] for e in els]);tree=cKDTree(xy);p=[]
 for e in root.iter(NS+'line'):
  if e.get('class')=='basepairs':
   ds,ii=tree.query([[float(e.get('x1')),float(e.get('y1'))],[float(e.get('x2')),float(e.get('y2'))]]);assert max(ds)<.03 and ii[0]!=ii[1];p.append(tuple(sorted(map(int,ii))))
 p=sorted(p);load=lambda x:json.loads(z.read('sources/'+x+'.json'))
 if n=='RF00177_large_RNAplot':
  d=load('RF00177_large_projection');q=sorted((a-1,b-1) for a,b in d['pairs']);s=d['sequence'];origin='Rfam consensus projection'
 elif n.endswith('_FR3D_RNAplot'):
  pid=n.split('_')[0];d=load(pid+'_FR3D_mapping');q=sorted((a-1,b-1) for a,b in d['displayed_nested_subset']);s=load(pid+'_residue_mapping')['local_sequence'];origin='PDB/FR3D nested subset'
 elif n.startswith('SRP_'):
  d=load(n.replace('_V33','')+'_mapped');q=dbpairs(d['dot_bracket']);s=d['sequence'];origin='Predicted SRP fold'
 else:
  d=load(n.replace('_RNAplot','')+'_fold');q=dbpairs(d['dot_bracket']);s=d['sequence'];origin='ViennaRNA predicted fold'
 assert s==seq and p==q and len({i for v in p for i in v})==2*len(p) and all(seq[a]+seq[b] in ALLOWED for a,b in p),'scientific source mismatch'
 stems=[];ps=set(p)
 for a,b in p:
  if (a-1,b+1) in ps:continue
  st=[]
  while (a,b) in ps:st.append((a,b));a+=1;b-=1
  if len(st)>=2:stems.append(st)
 return dict(id=n,seq=seq,xy=xy,pairs=p,stems=stems,origin=origin)
def fit(xy,box):
 x,y,X,Y=box;span=np.maximum(np.ptp(xy,axis=0),1e-8);sc=min((X-x)/span[0],(Y-y)/span[1]);return (xy-(xy.max(0)+xy.min(0))/2)*sc+[(x+X)/2,(y+Y)/2]
def pt(a):return tuple(map(float,a))
def choose(w,S):
 xy=fit(w['xy'],(.06*S,.14*S,.94*S,.83*S));nn=cKDTree(xy).query(xy,k=2)[0][:,1];r=max(4,min(23,int(np.median(nn)*.28)));scored=[]
 for st in w['stems']:
  ix=[i for p in st for i in p];clearance=min(nn[ix]);ok=clearance>=2.3*r
  for a,b in st:
   v=xy[b]-xy[a];L=np.linalg.norm(v);u=v/L;rel=xy-xy[a];along=rel@u;perp=np.linalg.norm(rel-along[:,None]*u,axis=1)
   if L<2.7*r or np.any((along>r)&(along<L-r)&(perp<r*.85)):ok=False;break
  if ok:scored.append((clearance,st))
 candidates=[]
 for (_,a),(_,b) in itertools.combinations(scored,2):
  ca=sum(w['seq'][i]+w['seq'][j] in ('GC','CG') for i,j in a);cb=sum(w['seq'][i]+w['seq'][j] in ('GC','CG') for i,j in b)
  if len(a)==len(b) and ca==cb:continue
  centers=xy[[i for st in (a,b) for p in st for i in p]]
  if cKDTree(centers).query(centers,k=2)[0][:,1].min()<2.3*r:continue
  candidates.append((min(len(a),len(b)),int(ca!=cb),min(nn[[i for st in (a,b) for p in st for i in p]]),a,b))
 if not candidates:raise ValueError('no two clear, distinct stems')
 _,_,_,a,b=max(candidates,key=lambda x:x[:3]);return {'purple':a,'orange':b},r

def legend(im):
 S=im.width;d=ImageDraw.Draw(im);y=.91*S;d.line((.045*S,.88*S,.955*S,.88*S),fill=(210,215,220),width=max(1,int(S*.001)))
 for k,(b,c) in enumerate(BASE.items()):
  x=(.06+.12*k)*S;r=.012*S;d.ellipse((x-r,y-r,x+r,y+r),fill=c);d.text((x+.02*S,y),b,fill=INK,font=font(.018*S,True),anchor='lm')
 for k,(name,c) in enumerate(REG.items()):
  x=(.56+.21*k)*S;d.line((x,y,x+.038*S,y),fill=c,width=max(3,int(.004*S)));d.text((x+.048*S,y),name,fill=INK,font=font(.016*S),anchor='lm')
 d.text((.055*S,.947*S),'Colored disks = bases; colored links = selected stem pairs; gray = other structure.',font=font(.015*S),fill=INK)
 d.text((.055*S,.968*S),'Only highlighted pairs are scored. Selected stems are complete uninterrupted stacks.',font=font(.013*S),fill=INK)
def draw_native(im,w,xy,r,groups,selected=True,local=None):
 d=ImageDraw.Draw(im);seq=w['seq'];n=len(seq);reg={tuple(p):g for g,st in groups.items() for p in st};nodes={i:g for g,st in groups.items() for p in st for i in p};rr=max(2,int(r*.72));local=set(range(n)) if local is None else set(local)
 for i in range(n-1):
  if i in local and i+1 in local:d.line((pt(xy[i]),pt(xy[i+1])),fill=BACK,width=max(1,int(r*.24)))
 for a,b in w['pairs']:
  if a in local and b in local:d.line((pt(xy[a]),pt(xy[b])),fill=PAIR,width=max(1,int(r*.28)))
 for i in local:
  if selected and i in nodes:continue
  x,y=xy[i];d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=WHITE,outline=BACK,width=max(1,int(r*.12)))
  if rr>=4:d.text((x,y),seq[i],font=font(rr*1.4,True),fill=INK,anchor='mm')
 if selected:
  for (a,b),g in reg.items():
   if a in local and b in local:d.line((pt(xy[a]),pt(xy[b])),fill=REG[g],width=max(3,int(r*.55)))
  for i,g in nodes.items():
   if i not in local:continue
   x,y=xy[i];d.ellipse((x-r,y-r,x+r,y+r),fill=BASE[seq[i]],outline=REG[g],width=max(3,int(r*.24)));d.text((x,y),seq[i],font=font(r*1.18,True),fill=INK,anchor='mm')
def render(w,groups,r,S,mode):
 im=Image.new('RGB',(S,S),WHITE);d=ImageDraw.Draw(im);d.text((.045*S,.023*S),'RNA | selected molecular stems',font=font(.028*S,True),fill=INK);d.text((.046*S,.061*S),f"{w['id'].replace('_RNAplot','')}  •  {len(w['seq'])} nt  •  {w['origin']}",font=font(.016*S),fill=INK);d.text((.046*S,.088*S),{'direct':'Direct scientific drawing','inset':'Overview + magnified native stem geometry','structured':'Explicit pair representation (comparison condition)'}[mode],font=font(.015*S),fill=INK)
 if mode=='direct':draw_native(im,w,fit(w['xy'],(.06*S,.14*S,.94*S,.83*S)),r,groups)
 elif mode=='inset':
  xy=fit(w['xy'],(.04*S,.17*S,.54*S,.79*S));rr=max(1,min(8,int(np.median(cKDTree(xy).query(xy,k=2)[0][:,1])*.24)));draw_native(im,w,xy,rr,groups,False)
  for k,(g,st) in enumerate(groups.items()):
   inds=sorted({i for p in st for i in p});coords=w['xy'][inds];pad=max(np.median(cKDTree(coords).query(coords,k=2)[0][:,1]),1);inside=np.flatnonzero(np.all((w['xy']>=coords.min(0)-pad)&(w['xy']<=coords.max(0)+pad),axis=1));y0=(.16+k*.345)*S;y1=y0+.29*S
   xy2=np.zeros_like(w['xy']);xy2[inside]=fit(w['xy'][inside],(.61*S,y0+.035*S,.94*S,y1-.025*S));rr2=max(4,min(int(S*.015),int(np.median(cKDTree(xy2[inds]).query(xy2[inds],k=2)[0][:,1])*.27)))
   d.rounded_rectangle((.58*S,y0,.96*S,y1),radius=int(S*.009),outline=(220,222,225),width=max(2,int(S*.002)));d.text((.59*S,y0+.006*S),g+' stem • magnified',font=font(.013*S,True),fill=INK);draw_native(im,w,xy2,rr2,{g:st},True,inside);mid=xy[inds].mean(0);d.text(pt(mid),g[0].upper(),font=font(max(15,.011*S),True),fill=INK,stroke_width=2,stroke_fill=WHITE,anchor='mm')
 else:
  for k,(g,st) in enumerate(groups.items()):
   x0=(.12+k*.48)*S;y0=.19*S;d.text((x0,y0-.045*S),g+' stem',font=font(.022*S,True),fill=INK);step=min(.073*S,.60*S/max(1,len(st)));rr=int(min(.022*S,step*.28))
   for row,(a,b) in enumerate(st):
    y=y0+row*step;xs=(x0+.07*S,x0+.25*S);d.line((xs[0],y,xs[1],y),fill=REG[g],width=max(3,int(rr*.55)))
    for x,i in zip(xs,(a,b)):
     d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=BASE[w['seq'][i]],outline=REG[g],width=max(3,int(rr*.24)));d.text((x,y),w['seq'][i],font=font(rr*1.18,True),fill=INK,anchor='mm')
    d.text((xs[0]-.032*S,y),str(a+1),font=font(.014*S),fill=INK,anchor='rm');d.text((xs[1]+.032*S,y),str(b+1),font=font(.014*S),fill=INK,anchor='lm')
 legend(im);return im

def mask(a,c,t=33):return cv2.inRange(a,np.maximum(0,np.array(c)-t).astype('uint8'),np.minimum(255,np.array(c)+t).astype('uint8'))
def read_groups(im,scope):
 # No source coordinates, pair list, expected counts or sequence.
 a=np.asarray(im.convert('RGB'));S=im.width;roi=a[round(.12*S):round(.865*S)];out={};nodes=[]
 for b,col in BASE.items():
  _,lab,stats,cent=cv2.connectedComponentsWithStats(mask(roi,col),8)
  for j in range(1,len(stats)):
   x,y,w,h,area=stats[j]
   if area<9:continue
   if min(w,h)<4 or max(w,h)>1.8*min(w,h):continue
   nodes.append((float(cent[j,0]),float(cent[j,1]),b,max(w,h)/2))
 if not nodes:raise ValueError('no readable highlighted bases')
 for g in scope:
  m=mask(roi,REG[g],35);_,lab,stats,cent=cv2.connectedComponentsWithStats(m,8);result=[];used=set()
  for j in range(1,len(stats)):
   x,y,w,h,area=stats[j]
   if area<6:continue
   hits=[]
   for i,(cx,cy,b,r) in enumerate(nodes):
    if not (x-r<=cx<=x+w+r and y-r<=cy<=y+h+r):continue
    rad=r+max(1,r*.17);angles=np.linspace(0,2*np.pi,24,endpoint=False);xx=np.rint(cx+rad*np.cos(angles)).astype(int);yy=np.rint(cy+rad*np.sin(angles)).astype(int);valid=(xx>=0)&(yy>=0)&(xx<lab.shape[1])&(yy<lab.shape[0]);hits_angle=[np.any(lab[max(0,py-1):py+2,max(0,px-1):px+2]==j) for px,py in zip(xx[valid],yy[valid])]
    if sum(hits_angle)>=12:hits.append(i)
   if len(hits)!=2 or any(i in used for i in hits):raise ValueError(g+': disconnected/merged pair stroke')
   i,k=hits;v=np.array(nodes[k][:2])-nodes[i][:2];L=np.linalg.norm(v);r1=nodes[i][3]+1;r2=nodes[k][3]+1
   if L<=r1+r2+2:raise ValueError(g+': insufficient pair stroke')
   t=np.linspace(r1/L,1-r2/L,max(5,int(L)));p=np.rint(np.array(nodes[i][:2])+t[:,None]*v).astype(int);mm=cv2.dilate(m,np.ones((3,3),np.uint8))
   if np.mean(mm[p[:,1],p[:,0]]>0)<.86:raise ValueError(g+': line interrupted')
   used.update(hits);result.append(''.join(sorted((nodes[i][2],nodes[k][2]))))
  if not result:raise ValueError(g+': no complete pairs')
  out[g]=C.Counter(result)
 return out

def source_evidence(w,groups):return {g:C.Counter(''.join(sorted(w['seq'][a]+w['seq'][b])) for a,b in st) for g,st in groups.items()}
Q={}
for g in REG:
 for op,q in [('count',f'How many displayed base pairs form the {g} stem?'),('gc',f'How many G–C or C–G pairs form the {g} stem?'),('mutation',f'If every C is replaced by A in the {g} stem, keeping endpoints fixed, how many displayed pairs become incompatible? Allow AU, UA, GC, CG, GU and UG only.'),('fraction',f'What fraction of displayed pairs in the {g} stem are G–C or C–G? Give a reduced fraction.')]:Q[g+'_'+op]=(q,(g,))
Q.update({'more_gc':('Which highlighted stem contains more G–C or C–G pairs? Answer purple or orange.',tuple(REG)),'more_pairs':('Which highlighted stem contains more displayed base pairs? Answer purple or orange.',tuple(REG)),'delta_gc':('What is the number of G–C or C–G pairs in the purple stem minus that in the orange stem?',tuple(REG)),'more_fraction':('Which highlighted stem has the greater fraction of G–C or C–G pairs? Answer purple or orange.',tuple(REG))})
def reference(w,groups,op):
 sc=Q[op][1];vals={}
 for g in sc:
  pairs=[w['seq'][a]+w['seq'][b] for a,b in groups[g]];gc=sum(x in ('GC','CG') for x in pairs);vals[g]=(len(pairs),gc,sum(x.replace('C','A') not in ALLOWED for x in pairs),Fraction(gc,len(pairs)))
 if len(sc)==1:return str(vals[sc[0]][{'count':0,'gc':1,'mutation':2,'fraction':3}[op.split('_')[1]]])
 a,b=(vals[g] for g in REG)
 if op=='delta_gc':return str(a[1]-b[1])
 k={'more_gc':1,'more_pairs':0,'more_fraction':3}[op];return None if a[k]==b[k] else 'purple' if a[k]>b[k] else 'orange'
def visual(e,op):
 def stats(g):
  c=e[g];n=sum(c.values());gc=c.get('CG',0);bad=sum(v for k,v in c.items() if frozenset(k.replace('C','A')) not in (frozenset('AU'),frozenset('GC'),frozenset('GU')));return n,gc,bad,Fraction(gc,n)
 sc=Q[op][1]
 if len(sc)==1:return str(stats(sc[0])[{'count':0,'gc':1,'mutation':2,'fraction':3}[op.split('_')[1]]])
 x,y=map(stats,REG)
 if op=='delta_gc':return str(x[1]-y[1])
 i={'more_gc':1,'more_pairs':0,'more_fraction':3}[op];return None if x[i]==y[i] else ('purple' if x[i]>y[i] else 'orange')
def verify_legend(im,master=None):
 S=im.width;M=master or S;ref=Image.new('RGB',(M,M),WHITE);legend(ref);ref=ref if M==S else ref.resize((S,S),Image.Resampling.LANCZOS);a=np.asarray(im)[int(.88*S):];b=np.asarray(ref)[int(.88*S):]
 # Text is visually present in the fixed legend; test foreground agreement rather than dilute over white background.
 fg=(np.min(b,axis=2)<220)|(np.min(a,axis=2)<220);return fg.any() and float(np.mean(np.abs(a[fg].astype(float)-b[fg])))<12

def run(args):
 out=Path(args.out);(out/'images').mkdir(parents=True,exist_ok=True);z=zipfile.ZipFile(args.input);names=[n[7:-4] for n in z.namelist() if n.startswith('native/') and n.endswith('.svg') and ('_FR3D_RNAplot' in n or n.startswith('native/RF') and n.endswith('_RNAplot.svg') or n.startswith('native/SRP_'))];bins=C.defaultdict(list)
 for n in sorted(set(names)):bins[n.split('_')[0] if n.startswith('RF') else 'PDB' if '_FR3D_' in n else 'SRP'].append(n)
 order=['RF00177_large_RNAplot','3SKI_FR3D_RNAplot','6P2H_FR3D_RNAplot','SRP_125_V33'];seen=set();records=[];tasks=[];worlds=[];tests=[];fail=[]
 while any(bins.values()):
  for k in sorted(bins):
   if bins[k]:
    n=bins[k].pop(0)
    if n not in order:order.append(n)
 for n in order:
  if len(worlds)>=args.worlds:break
  try:
   w=read_world(z,n);key=(w['seq'],tuple(w['pairs']));
   if key in seen:continue
   seen.add(key);S=3600 if len(w['seq'])>500 else args.high;groups,r=choose(w,S)
  except Exception as ex:fail.append({'world':n,'reason':str(ex) or type(ex).__name__});continue
  src=source_evidence(w,groups);worlds.append({'world':n,'length':len(w['seq']),'origin':w['origin'],'sequence':w['seq'],'pairs':w['pairs'],'selected_stems':groups,'reference_evidence':src});print('world',n,'length',len(w['seq']),flush=True)
  for mode in args.modes:
   original=render(w,groups,r,S,mode)
   for size in dict.fromkeys([S,*args.lower]):
    im=original if size==S else original.resize((size,size),Image.Resampling.LANCZOS);fn=f'{n}_{mode}_{size}.png';path=out/'images'/fn;im.save(path);im=Image.open(path).convert('RGB');leg=verify_legend(im,S);decoded={};errors={}
    for g in REG:
     try:
      e=read_groups(im,(g,));assert e[g]==src[g],'recovered pair multiset differs from scientific source';assert leg,'legend contract mismatch';decoded.update(e)
     except Exception as ex:errors[g]=str(ex) or type(ex).__name__
    accepted=[];sha=hashlib.sha256(path.read_bytes()).hexdigest()
    for op,(q,scope) in Q.items():
     ref=reference(w,groups,op)
     if ref is None or not all(g in decoded for g in scope):continue
     answer=visual(decoded,op);assert answer==ref,'independent solver disagreement';accepted.append(op);tasks.append({'image':fn,'world':n,'representation':mode,'resolution':size,'operation':op,'question':q,'answer':ref,'pixel_answer':answer,'scope':scope,'decoded_evidence':{g:decoded[g] for g in scope},'image_sha256':sha})
    records.append({'image':fn,'world':n,'mode':mode,'resolution':size,'scopes_passed':list(decoded),'accepted_questions':accepted,'errors':errors});print(mode,size,len(accepted),errors,flush=True)
    if size==S and decoded:
     a=np.array(im);g=next(iter(decoded));roi=a[int(.12*size):int(.865*size)];roi[mask(roi,REG[g],40)>0]=WHITE;bad=Image.fromarray(a)
     try:bad_e=read_groups(bad,(g,));ok=bad_e[g]!=src[g]
     except Exception:ok=True
     tests.append({'world':n,'mode':mode,'test':'erase selected region connections','pass':ok});other=next(x for x in REG if x!=g)
     if other in decoded:
      try:ok=read_groups(bad,(other,))[other]==src[other]
      except Exception:ok=False
      tests.append({'world':n,'mode':mode,'test':'unrelated scope survives deletion','pass':ok})
     a=np.array(im);a[int(.88*size):]=255;tests.append({'world':n,'mode':mode,'test':'erase legend','pass':not verify_legend(Image.fromarray(a))})
  (out/'report.json').write_text(json.dumps({'worlds':worlds,'images':records,'tasks':tasks,'tests':tests,'rejections':fail},indent=2))
 print('DONE',len(worlds),len(records),len(tasks),sum(t['pass'] for t in tests),len(tests),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--input',default='rnaforge_v33_20261206_122317_455687.zip');p.add_argument('--out',default='scoped_output');p.add_argument('--worlds',type=int,default=8);p.add_argument('--high',type=int,default=1600);p.add_argument('--lower',type=int,nargs='*',default=[800]);p.add_argument('--modes',nargs='+',choices=['direct','inset','structured'],default=['direct','inset','structured']);run(p.parse_args())

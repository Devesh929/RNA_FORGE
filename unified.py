"""RNAForge V4: unified scientific rendering and bounded QA certification."""
import argparse, collections as C, hashlib, html, json, itertools, zipfile
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import cv2
cv2.setNumThreads(1)
from PIL import Image
from scipy.spatial import cKDTree
import scoped as S
import native_pilot as N
import extra as E
import biology as B
DEFAULT=dict(target_images=600,world_limit=80,scopes_per_world=6,high_resolution=1800,large_resolution=4200,lower_resolutions=[800,400],representations=['direct','structured'],clovers=20,dotplots=20,alignment_variants=6,pdb_limit=8,angles=[20,75],large_members=5,topology_arcs=24,include_native=True,include_scoped=True,max_questions_per_image=0,seed=42)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,default=lambda x:x.item() if isinstance(x,np.generic) else str(x)))
def jsonl(p,rows):
 with p.open('w') as f:
  for r in rows:f.write(json.dumps(r,default=str)+'\n')
def choices(w,size,limit):
 xy=S.fit(w['xy'],(.06*size,.14*size,.94*size,.83*size));nn=cKDTree(xy).query(xy,k=2)[0][:,1];r=max(4,min(27,int(np.median(nn)*.28)));good=[]
 for st in w['stems']:
  ids=[i for p in st for i in p];cl=min(nn[ids]);ok=cl>=2.3*r
  for a,b in st:
   v=xy[b]-xy[a];L=np.linalg.norm(v)
   if L<2.7*r:ok=False;break
   u=v/L;rel=xy-xy[a];along=rel@u;perp=np.linalg.norm(rel-along[:,None]*u,axis=1)
   if np.any((along>r)&(along<L-r)&(perp<r*.85)):ok=False;break
  if ok:good.append((cl,st))
 cand=[]
 for (ca,a),(cb,b) in itertools.combinations(good,2):
  ga=sum(w['seq'][i]+w['seq'][j] in ('GC','CG') for i,j in a);gb=sum(w['seq'][i]+w['seq'][j] in ('GC','CG') for i,j in b)
  if len(a)==len(b) and ga==gb:continue
  cand.append((min(len(a),len(b)),int(ga!=gb),min(ca,cb),a,b))
 cand.sort(key=lambda x:x[:3],reverse=True);used=set();out=[]
 while cand and len(out)<limit:
  j=max(range(len(cand)),key=lambda j:(sum(tuple(x) not in used for x in cand[j][3:]),-j));a,b=cand.pop(j)[3:];used.update([tuple(a),tuple(b)]);out.append(({'purple':a,'orange':b},r))
 return out
def worlds(z,cfg,fail):
 names=[n[7:-4] for n in z.namelist() if n.startswith('native/') and n.endswith('.svg') and ('_FR3D_RNAplot' in n or (n.startswith('native/RF') and n.endswith('_RNAplot.svg')) or n.startswith('native/SRP_'))];bins=C.defaultdict(list)
 for n in sorted(set(names)):bins[n.split('_')[0] if n.startswith('RF') else 'PDB' if '_FR3D_' in n else 'SRP'].append(n)
 order=['RF00177_large_RNAplot','3SKI_FR3D_RNAplot','6P2H_FR3D_RNAplot','SRP_125_V33']
 while any(bins.values()):
  for k in sorted(bins):
   if bins[k]:
    n=bins[k].pop(0)
    if n not in order:order.append(n)
 seen=set();out=[]
 def add(w):
  key=(w['seq'],tuple(w['pairs']))
  if key not in seen:seen.add(key);out.append(w)
 for n in order:
  try:add(S.read_world(z,n))
  except Exception as e:fail.append(dict(world=n,reason=str(e) or type(e).__name__))
 try:
  for w in N.clover_worlds(z,cfg['clovers']):add(w)
 except Exception as e:fail.append(dict(stage='clover',reason=str(e)))
 try:
  for w in B.large_worlds(z,cfg.get('large_members',0)):add(w)
 except Exception as e:fail.append(dict(stage='large projections',reason=str(e)))
 return out[:cfg['world_limit']]
def scoped_run(z,cfg,out,budget):
 images=out/'images';images.mkdir(parents=True);fail=[];records=[];tasks=[];tests=[];sources=[];plans=[]
 S.BACK=(55,64,72);S.PAIR=(104,116,128)
 for w in worlds(z,cfg,fail):
  high=cfg['large_resolution'] if len(w['seq'])>500 else cfg['high_resolution'];cs=choices(w,high,cfg['scopes_per_world'])
  if not cs:fail.append(dict(world=w['id'],reason='no clear distinct stems'));continue
  plans.append((w,high,cs));sources.append({k:v for k,v in w.items() if k not in ('xy','stems')}|{'coordinates':w['xy'].tolist()})
 print('Eligible scoped molecular worlds:',len(plans),flush=True)
 for v in range(cfg['scopes_per_world']):
  for w,high,cs in plans:
   if v>=len(cs):continue
   groups,r=cs[v];src=S.source_evidence(w,groups);group=f"{w['id']}_scope{v:02d}".replace('/','_');sizes=[x for x in dict.fromkeys([high,*cfg['lower_resolutions']]) if x<=high]
   if len(records)+len(sizes)*len(cfg['representations'])>budget:continue
   for mode in cfg['representations']:
    original=S.render(w,groups,r,high,mode)
    for size in sizes:
     im=original if size==high else original.resize((size,size),Image.Resampling.LANCZOS);fn=f'{group}_{mode}_{size}.png';p=images/fn;im.save(p);im=Image.open(p).convert('RGB');leg=S.verify_legend(im,high);decoded={};errors={};necessary={}
     for g in S.REG:
      try:
       e=S.read_groups(im,(g,));assert e[g]==src[g],'source vs pixel mismatch';assert leg,'legend mismatch';decoded.update(e)
      except Exception as ex:errors[g]=str(ex) or type(ex).__name__
     for g in decoded:
      a=np.array(im);roi=a[int(.12*size):int(.865*size)];roi[S.mask(roi,S.REG[g],40)>0]=255
      try:ok=S.read_groups(Image.fromarray(a),(g,))[g]!=src[g]
      except Exception:ok=True
      necessary[g]=bool(ok);tests.append(dict(image=fn,test='remove scoped pair strokes',scope=g,passed=bool(ok)))
     accepted=[];h=sha(p)
     for op,(q,scope) in S.Q.items():
      ref=S.reference(w,groups,op)
      if ref is None or not all(g in decoded and necessary[g] for g in scope):continue
      ans=S.visual(decoded,op)
      if ref!=ans:fail.append(dict(image=fn,operation=op,reason='solver mismatch'));continue
      accepted.append(op);tasks.append(dict(image=fn,world=w['id'],group=group,representation=mode,resolution=size,family='scoped_'+('large_rRNA' if len(w['seq'])>500 else 'cloverleaf' if 'cloverleaf' in w['origin'] else 'secondary_structure'),question=q,answer=ref,pixel_answer=ans,operation=op,scope=list(scope),evidence={g:dict(decoded[g]) for g in scope},image_sha256=h,source_pairs={g:groups[g] for g in scope}))
     records.append(dict(image=fn,world=w['id'],group=group,representation=mode,width=size,height=size,accepted_questions=accepted,errors=errors))
   print('scoped',group,len(records),'images',len(tasks),'QA',flush=True)
   if len(records)>=budget:break
  if len(records)>=budget:break
  dump(out/'checkpoint.json',dict(assets=records,tasks=tasks,tests=tests,rejections=fail,worlds=sources))
 return dict(assets=records,tasks=tasks,tests=tests,rejections=fail,worlds=sources)
def native_run(path,cfg,out):
 N.Q.clear();N.TEST.clear();N.REJ.clear();N.ASSETS.clear();N.INPUTS.clear();E.P=N;E.ALIGNMENT_VARIANTS=cfg['alignment_variants'];E.PDB_LIMIT=cfg['pdb_limit'];E.ANGLES=cfg['angles']
 N.run(SimpleNamespace(input=str(path),out=str(out),clovers=cfg['clovers'],dotplots=cfg['dotplots']))
 with zipfile.ZipFile(path) as z:
  for w in B.large_worlds(z,cfg.get('large_members',0)):
   try:
    classes=w['conservation_classes'];opts=choices(w,cfg['large_resolution'],3)
    for kind,cl in [('conservation',classes),('variable',[{'low':'high','middle':'middle','high':'low','missing':'missing'}[c] for c in classes])]:
     for i,(groups,r) in enumerate(opts):
      before=len(N.Q);p=out/'images'/(w['id']+'_'+kind+f'_scope{i}.png');im=N.store(N.make_ann(w,groups,cl,kind,cfg['large_resolution'],r),p,kind,w['id']);N.ann_tasks(p,im,w,groups,cl,kind)
      if len(N.Q)>before:break
   except Exception as e:N.REJ.append(dict(world=w['id'],reason=str(e) or type(e).__name__))
  B.topology_tasks(worlds(z,cfg,N.REJ),out/'images',cfg.get('topology_arcs',0))
 report=dict(assets=N.ASSETS,tasks=N.Q,tests=N.TEST,rejections=N.REJ,input_members=sorted(N.INPUTS));dump(out/'report.json',report);return report
def gallery(out,assets,tasks):
 by=C.defaultdict(list)
 for t in tasks:by[t['image']].append(t)
 parts=['<!doctype html><meta charset=utf-8><title>RNAForge V4</title><style>body{font:16px system-ui;max-width:1300px;margin:auto;padding:24px;color:#172332}article{border-bottom:1px solid #ccd4da;padding:20px 0}img{max-width:100%;max-height:720px}details{margin:8px 0}small{color:#566}</style><h1>RNAForge V4 — accepted scientific figures</h1><p>Click an image for full resolution. Expand a question to reveal its answer.</p>']
 for a in assets:
  f=a['image'];qs=by[f]
  if not qs:continue
  parts.append(f'<article><h2>{html.escape(qs[0]["family"])}</h2><small>{html.escape(f)} · {len(qs)} questions</small><br><a href="images/{html.escape(f)}"><img loading="lazy" src="images/{html.escape(f)}"></a>')
  for t in qs:parts.append(f'<details><summary>{html.escape(t["question"])}</summary><b>{html.escape(str(t["answer"]))}</b> — {t["task_id"]}</details>')
  parts.append('</article>')
 (out/'gallery.html').write_text('\n'.join(parts))
def run(input_path,out,cfg):
 out=Path(out);out.mkdir(parents=True,exist_ok=False);(out/'images').mkdir();(out/'rejected_images').mkdir();dump(out/'config.json',cfg)
 zpath=Path(input_path).resolve();z=zipfile.ZipFile(zpath);assert z.testzip() is None;dump(out/'source_manifest.json',{'archive_sha256':sha(zpath),'members':{n:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if not n.endswith('/')}})
 empty=lambda:dict(assets=[],tasks=[],tests=[],rejections=[],worlds=[])
 native=native_run(zpath,cfg,out/'native_run') if cfg['include_native'] else empty()
 scoped=scoped_run(z,cfg,out/'scoped_run',max(0,cfg['target_images']-len(native['assets']))) if cfg['include_scoped'] and len(native['assets'])<cfg['target_images'] else empty()
 assets=[];tasks=[];tests=[];rejections=[];seen=set()
 for branch,report in [('native',native),('scoped',scoped)]:
  tests.extend([dict(t,branch=branch) for t in report['tests']]);rejections.extend([dict(t,branch=branch) for t in report['rejections']]);by=C.defaultdict(list)
  for t in report['tasks']:by[t['image']].append(t)
  failed={t['image'] for t in report['tests'] if 'image' in t and not t.get('passed',t.get('pass',False))}
  for a in report['assets']:
   if len(assets)>=cfg['target_images']:break
   f=a['image'];p=out/(branch+'_run')/'images'/f
   if not p.is_file():rejections.append(dict(branch=branch,image=f,reason='missing file'));continue
   h=sha(p);fn=branch+'_'+f;qs=by[f];accepted=bool(qs) and f not in failed and h not in seen and all(t['image_sha256']==h and str(t['answer'])==str(t['pixel_answer']) for t in qs)
   if not accepted:rejections.append(dict(branch=branch,image=f,reason='no certified tasks, failed test, duplicate, or integrity failure'))
   seen.add(h);(out/('images' if accepted else 'rejected_images')/fn).write_bytes(p.read_bytes());assets.append(dict(a,image=fn,sha256=h,branch=branch,accepted=accepted))
   if not accepted:continue
   for t in (qs[:cfg['max_questions_per_image']] if cfg.get('max_questions_per_image',0)>0 else qs):
    t=dict(t,image=fn,branch=branch);t['task_id']=hashlib.sha256((fn+'\n'+t['question']).encode()).hexdigest()[:24];t['validation_protocol']='scoped pairing/legend recovery and evidence-removal' if branch=='scoped' else 'family-specific saved-PNG evidence recovery';tasks.append(t)
 for t in tasks:
  w=str(t['world']);g='RF00005' if t['family'] in ('cloverleaf','scoped_cloverleaf') else 'SRP' if w.startswith('SRP') else w.split('_')[0];t['split_group']=g;t['split']='holdout' if int(hashlib.sha256((str(cfg['seed'])+g).encode()).hexdigest(),16)%5==0 else 'development'
 matches=C.defaultdict(list)
 for t in tasks:
  if t['branch']=='scoped':matches[(t['group'],t['operation'],str(t['answer']))].append(t)
 groups=[dict(group=k[0],operation=k[1],answer=k[2],tasks=[t['task_id'] for t in ts],representations=sorted({t['representation'] for t in ts}),resolutions=sorted({t['resolution'] for t in ts})) for k,ts in matches.items() if len(ts)>1]
 assert len({t['task_id'] for t in tasks})==len(tasks)
 for t in tasks:assert sha(out/'images'/t['image'])==t['image_sha256'] and str(t['answer'])==str(t['pixel_answer'])
 summary=dict(candidate_target=cfg['target_images'],candidate_images=len(assets),accepted_images=sum(a['accepted'] for a in assets),rejected_images=sum(not a['accepted'] for a in assets),verified_tasks=len(tasks),distinct_question_texts=len({t['question'] for t in tasks}),source_world_labels=len({t['world'] for t in tasks}),task_families=dict(C.Counter(t['family'] for t in tasks)),tests_passed=sum(bool(t.get('passed',t.get('pass',False))) for t in tests),tests_total=len(tests),matched_groups=len(groups),matched_representation_groups=sum(len(g['representations'])>1 for g in groups),target_met=len(assets)>=cfg['target_images'],nonempty_validation=bool(tasks))
 summary['accepted_image_families']={k:len({t['image'] for t in tasks if t['family']==k}) for k in summary['task_families']}
 dump(out/'summary.json',summary);dump(out/'assets.json',assets);dump(out/'tests.json',tests);dump(out/'rejections.json',rejections);dump(out/'worlds.json',scoped['worlds']);jsonl(out/'tasks.jsonl',tasks);jsonl(out/'prompts.jsonl',[{k:t[k] for k in ('task_id','image','question','split','family')} for t in tasks]);jsonl(out/'matched_experiments.jsonl',groups);jsonl(out/'certificates.jsonl',[dict(task_id=t['task_id'],image=t['image'],image_sha256=t['image_sha256'],reference_answer=t['answer'],pixel_answer=t['pixel_answer'],validation_protocol=t['validation_protocol'],operation=t['operation'],evidence=t['evidence']) for t in tasks]);gallery(out,assets,tasks)
 (out/'README.md').write_text('RNAForge V4 integration candidate\n\nimages/ contains only accepted PNGs. rejected_images/ contains uncertified candidates. See summary.json, config.json, source_manifest.json, gallery.html, tasks.jsonl, prompts.jsonl, matched_experiments.jsonl, tests.json and rejections.json. Branch subfolders hold raw reports.\n\n'+Path(__file__).with_name('PROTOCOLS.md').read_text()+'\n\nScoped tasks additionally test removal of named pairing strokes. This is not proof that all possible shortcuts are absent. Split is provisional, not homology-audited. No external expert audit, public redistribution clearance or model evaluation. The candidate budget may be underfilled to preserve matched blocks or if distinct scopes run out.\n')
 print(json.dumps(summary,indent=2),flush=True);return summary
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--out',required=True);p.add_argument('--config');p.add_argument('--smoke',action='store_true');a=p.parse_args();cfg=DEFAULT.copy()
 if a.smoke:cfg.update(target_images=64,world_limit=6,scopes_per_world=1,clovers=4,dotplots=4,alignment_variants=2,pdb_limit=3,lower_resolutions=[800],large_members=1,topology_arcs=4)
 if a.config:cfg.update(json.loads(Path(a.config).read_text()))
 run(a.input,a.out,cfg)

"""Separate-process adapter for the original V4 engine. No mock generation."""
from __future__ import annotations
import argparse, json, zipfile, sys
from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import numpy as np
import unified as U
import native_pilot as N
import scoped as S
import extra as E
import biology as B
import audit

# Selective modes reuse the exact existing renderer and QA routines. Original V4 remains unchanged.
def native_selected(path,cfg,out,mode):
 N.Q.clear();N.TEST.clear();N.REJ.clear();N.ASSETS.clear();N.INPUTS.clear()
 E.P=N;E.ALIGNMENT_VARIANTS=cfg['alignment_variants'];E.PDB_LIMIT=cfg['pdb_limit'];E.ANGLES=cfg['angles']
 out=Path(out);images=out/'images';images.mkdir(parents=True)
 with zipfile.ZipFile(path) as z:
  if mode=='cloverleaf':
   for k,w in enumerate(N.clover_worlds(z,cfg['clovers'])):
    try:
     groups,r=S.choose(w,1800);p=images/f'clover_{k}.png';im=N.store(N.make_ann(w,groups,list(w['seq']),'cloverleaf',1800,r),p,'cloverleaf',w['id']);N.ann_tasks(p,im,w,groups,list(w['seq']),'cloverleaf')
    except Exception as e:N.REJ.append(dict(world=w['id'],reason=str(e) or type(e).__name__))
    print('cloverleaf',k+1,'QA',len(N.Q),flush=True)
  elif mode=='dotplot':N.dp_tasks(z,images,cfg['dotplots'])
  elif mode=='topology_arcs':B.topology_tasks(U.worlds(z,cfg,N.REJ),images,cfg['topology_arcs'])
  elif mode=='crossing_arcs':N.arc_tasks(z,images)
  elif mode=='comparative_arcs':E.alignment_tasks(z,images)
  elif mode=='3d_projection':E.molecular_tasks(z,images)
  elif mode in ('multichain_contacts','interaction_arcs'):E.contact_tasks(z,images)
  elif mode=='alternative_folds':E.alternative_tasks(z,images)
  elif mode in ('conservation','variable','shape'):
   names=['RF00177_large_RNAplot'] if mode!='shape' else ['SRP_65_V33','SRP_80_V33','SRP_95_V33','SRP_110_V33','SRP_125_V33']
   for name in names:
    try:
     w=S.read_world(z,name)
     if mode!='shape':
      d=N.load(z,'sources/RF00177_large_projection.json');a=N.aln(z,'RF00177_large');row=next(r for r in a if r.id==d['source_member']);raw=str(row.seq).upper().replace('T','U');cols=[i for i,c in enumerate(raw) if c in 'ACGU'];assert ''.join(raw[i] for i in cols)==w['seq'];arr=np.array([list(str(r.seq).upper().replace('T','U')) for r in a]);cov=np.isin(arr[:,cols],list('ACGU')).sum(0);identity=(arr[:,cols]==np.array(list(w['seq']))).sum(0)/np.maximum(cov,1);classes=['missing' if c<20 else 'low' if v<.65 else 'middle' if v<.9 else 'high' for c,v in zip(cov,identity)];size=4200
      if mode=='variable':classes=[{'low':'high','middle':'middle','high':'low','missing':'missing'}[c] for c in classes]
     else:
      d=N.load(z,'sources/'+name.replace('_V33','')+'_mapped.json');classes=['missing' if str(i+1) not in d['values'] else 'low' if d['values'][str(i+1)]<.3 else 'middle' if d['values'][str(i+1)]<1 else 'high' for i in range(len(w['seq']))];size=1800
     groups,r=S.choose(w,size);p=images/(name+'_'+mode+'.png');im=N.store(N.make_ann(w,groups,classes,mode,size,r),p,mode,w['id']);N.ann_tasks(p,im,w,groups,classes,mode)
    except Exception as e:N.REJ.append(dict(world=name,reason=str(e) or type(e).__name__))
    print(mode,name,'QA',len(N.Q),flush=True)
  else:raise ValueError('Unknown native mode '+mode)
 # The contact generator emits two native families; retain only selected candidates and their checks.
 assets=[a for a in N.ASSETS if a['family']==mode];names={a['image'] for a in assets}
 report=dict(assets=assets,tasks=[t for t in N.Q if t['image'] in names],tests=[t for t in N.TEST if t.get('image') in names],rejections=N.REJ,input_members=sorted(N.INPUTS));U.dump(out/'report.json',report)
 print('Native candidate records:',len(assets),'QA',len(report['tasks']),flush=True);return report

def main():
 p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--out',required=True);p.add_argument('--config',required=True);p.add_argument('--mode',required=True);p.add_argument('--archive',required=True);args=p.parse_args()
 cfg=U.DEFAULT.copy();cfg.update(json.loads(Path(args.config).read_text()));mode=args.mode
 if mode.startswith('scoped_'):
  cfg.update(include_native=False,include_scoped=True)
  original=U.worlds
  def selected(z,c,f):
   lim=c['world_limit'];allw=original(z,dict(c,world_limit=200),f)
   def fam(w):return 'scoped_large_rRNA' if len(w['seq'])>500 else 'scoped_cloverleaf' if 'cloverleaf' in w['origin'] else 'scoped_secondary_structure'
   return [w for w in allw if fam(w)==mode][:lim]
  U.worlds=selected
 elif mode=='mixed':cfg.update(include_native=True,include_scoped=True)
 else:
  cfg.update(include_native=True,include_scoped=False);U.native_run=lambda path,c,out:native_selected(path,c,out,mode)
 print('Running V4 protocol:',mode,flush=True)
 summary=U.run(args.input,args.out,cfg)
 # Audit only a nonempty accepted dataset; otherwise preserve rejection evidence and export.
 if summary['verified_tasks']:audit.audit(args.out)
 audit.export(args.out,args.archive)
 print('Archive ready:',args.archive,flush=True)
if __name__=='__main__':main()

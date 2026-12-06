"""Release integrity audit and export. Does not relabel a hash audit as pixel replay."""
import csv,hashlib,json,collections as C,zipfile,sys
from pathlib import Path
from PIL import Image

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
def audit(root):
 root=Path(root);tasks=rows(root/'tasks.jsonl');assets=json.loads((root/'assets.json').read_text());certs=rows(root/'certificates.jsonl');prompts=rows(root/'prompts.jsonl');groups=rows(root/'matched_experiments.jsonl');summary=json.loads((root/'summary.json').read_text());tests=json.loads((root/'tests.json').read_text())
 by={t['task_id']:t for t in tasks};c={t['task_id']:t for t in certs};a={r['image']:r for r in assets};p={r['task_id']:r for r in prompts};assert len(by)==len(tasks)==len(certs)==len(c)==len(prompts)==len(p)>0
 acc={r['image'] for r in assets if r['accepted']};assert acc=={x.name for x in (root/'images').glob('*.png')}=={t['image'] for t in tasks};assert len({a[f]['sha256'] for f in acc})==len(acc)
 for f in acc:
  x=root/'images'/f;assert sha(x)==a[f]['sha256'];im=Image.open(x);im.verify();assert list(Image.open(x).size)==[a[f]['width'],a[f]['height']]
 for t in tasks:
  q=c[t['task_id']];assert str(t['answer'])==str(t['pixel_answer'])==str(q['reference_answer'])==str(q['pixel_answer']);assert t['image_sha256']==q['image_sha256']==a[t['image']]['sha256'];assert q['evidence']==t['evidence'] and t['evidence'] is not None;assert p[t['task_id']]['question']==t['question'] and p[t['task_id']]['image']==t['image'];assert 'answer' not in p[t['task_id']]
 for g in groups:
  ts=[by[x] for x in g['tasks']];assert len({t['group'] for t in ts})==len({t['operation'] for t in ts})==len({str(t['answer']) for t in ts})==1;assert len({t['split'] for t in ts})==1
 dev=[t for t in tasks if t['split']=='development'];hold=[t for t in tasks if t['split']=='holdout'];assert not ({t['split_group'] for t in dev}&{t['split_group'] for t in hold})
 qmap=C.defaultdict(C.Counter)
 for t in dev:qmap[t['question']][str(t['answer'])]+=1
 common=C.Counter(str(t['answer']) for t in dev);fallback=common.most_common(1)[0][0] if common else None;correct=sum((qmap[t['question']].most_common(1)[0][0] if qmap[t['question']] else fallback)==str(t['answer']) for t in hold)
 strata=C.defaultdict(C.Counter)
 for t in tasks:strata[(t['family'],t['operation'])][str(t['answer'])]+=1
 bias=[dict(family=k[0],operation=k[1],count=sum(v.values()),majority_fraction=max(v.values())/sum(v.values()),answers=dict(v)) for k,v in sorted(strata.items())]
 report=dict(accepted_image_integrity=f'{len(acc)}/{len(acc)}',certificate_integrity=f'{len(tasks)}/{len(tasks)}',matched_group_integrity=f'{len(groups)}/{len(groups)}',unique_accepted_image_hashes=len(acc),test_failures=sum(not t.get('passed',t.get('pass',False)) for t in tests),development_tasks=len(dev),holdout_tasks=len(hold),question_only_lookup_correct=correct,question_only_lookup_total=len(hold),question_only_lookup_accuracy=correct/len(hold) if hold else None,majority_strata=bias,limitations=['This is a record and image-integrity audit; generation executed family-specific pixel decoders.','Split groups are provisional; not a homology or expert review.','Question-only baseline is a simple exact-wording lookup, not a VLM result.','No claim of universal visual correctness, full-structure reconstruction, or complete shortcut elimination.'])
 (root/'integrity_audit.json').write_text(json.dumps(report,indent=2));
 # Blind review sample: one question per image, up to five distinct images per family.
 with (root/'human_audit.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['task_id','image','family','question','reviewer_answer','question_clear','image_readable','scientific_valid','notes']);count=C.Counter();seen=set()
  for t in sorted(tasks,key=lambda t:hashlib.sha256(t['task_id'].encode()).hexdigest()):
   if count[t['family']]>=5 or t['image'] in seen:continue
   w.writerow([t['task_id'],'images/'+t['image'],t['family'],t['question'],'','','','','']);count[t['family']]+=1;seen.add(t['image'])
 print('Integrity audit:',len(acc),'unique images,',len(tasks),'QA,',len(groups),'matched groups;',len(hold),'holdout tasks',flush=True);return report

def export(root,filename):
 root=Path(root)
 with zipfile.ZipFile(filename,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
  for p in sorted(root.rglob('*')):
   if not p.is_file():continue
   rel=p.relative_to(root)
   if rel.parts[0] in ('native_run','scoped_run') and 'images' in rel.parts:continue
   z.write(p,str(rel))
 with zipfile.ZipFile(filename) as z:assert z.testzip() is None
 return Path(filename)
if __name__=='__main__':
 audit(sys.argv[1]);print(export(sys.argv[1],sys.argv[2]))

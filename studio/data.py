"""Read-only access to V4 exports; no extraction of user archives."""
from __future__ import annotations
import csv, hashlib, io, json, re, unicodedata, zipfile
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from PIL import Image

FAMILIES = {
 'scoped_large_rRNA': ('Large ribosomal RNA', 'Architecture', 'Read selected helix relationships in a dense RNA fold.', 'Only named stems are certified.'),
 'conservation': ('Conservation maps', 'Evolution', 'Interpret sequence identity at paired nucleotide endpoints.', 'Identity bins describe the cached alignment, not experimental folding.'),
 'variable': ('Variable sites', 'Evolution', 'Read variable-site classes on a full RNA structure.', 'Selected endpoints and legend bins only.'),
 'cloverleaf': ('tRNA cloverleaf', 'Architecture', 'Inspect projected consensus stems in a conventional four-arm layout.', 'Projected consensus, not experimental confirmation.'),
 'scoped_cloverleaf': ('Cloverleaf · matched views', 'Architecture', 'Compare stem composition across direct and structured figures.', 'The named colored pairing links are certified.'),
 'scoped_secondary_structure': ('Branched secondary RNA', 'Architecture', 'Trace named stems, compare pair types and reason about mutations.', 'Fixed-endpoint mutation compatibility is not refolding.'),
 'shape': ('SHAPE reactivity', 'Experiment', 'Relate displayed chemical-probing bins to selected pairing links.', 'Mapped measurements on predicted folds, not measured structures.'),
 'dotplot': ('Pairing probabilities', 'Prediction', 'Infer pairing probabilities from visible square areas and MFE marks.', 'Thresholds use rounding intervals; ambiguous comparisons rejected.'),
 'topology_arcs': ('Molecular topology', 'Architecture', 'Reason about hairpins, bulges, internal loops and junctions.', 'Topology refers to the displayed nested graph.'),
 'crossing_arcs': ('Crossing pairs', 'Interactions', 'Count interleaved pair endpoints in sequence order.', 'Sequence crossings are not physical 3D intersections.'),
 'comparative_arcs': ('Comparative alignments', 'Evolution', 'Read aligned substitution classes and consensus arcs.', 'Compatible substitutions are not statistical covariation significance.'),
 '3d_projection': ('3D molecular projection', 'Spatial', 'Compare labeled projected positions on deposited-coordinate cartoons.', 'Image-plane geometry only, not hidden 3D distances.'),
 'multichain_contacts': ('Multichain contacts', 'Interactions', 'Distinguish interchain and intrachain displayed contacts.', 'Only displayed contact subsets are scored.'),
 'interaction_arcs': ('Noncanonical interactions', 'Interactions', 'Interpret displayed FR3D contact classes.', 'Not atomic or Leontis-Westhof glyph verification.'),
 'alternative_folds': ('Alternative folds', 'Prediction', 'Compare shared and changed pair sets across predicted folds.', 'Cached predictions, sometimes constructed sequence inputs.'),
}
FORMULAS = {
 'scoped_large_rRNA': 'GC fraction = (GC + CG) / displayed pairs; mutation compatibility uses AU, UA, GC, CG, GU, UG.',
 'scoped_secondary_structure': 'Count pair classes; compare counts or apply the specified substitution to fixed endpoints.',
 'scoped_cloverleaf': 'Count pair classes; compare counts or apply the specified substitution to fixed endpoints.',
 'cloverleaf': 'Count the relevant endpoint or pair class from the displayed links.',
 'conservation': 'Count endpoints or pairs that satisfy the displayed identity bin.',
 'variable': 'Count endpoints or pairs that satisfy the displayed variability bin.',
 'shape': 'Count the displayed reactivity classes at selected endpoints.',
 'dotplot': 'p ≈ (visible square side / full-probability side)²; compare rounding intervals.',
 'crossing_arcs': 'Two pairs cross in sequence order if a < c < b < d or c < a < d < b.',
 'topology_arcs': 'Build a nesting tree of displayed pairs; classify loop nodes by children and gaps.',
 'comparative_arcs': 'Count alignment rows in the requested class at both paired columns.',
 '3d_projection': 'Projected distance = sqrt((x₁ − x₂)² + (y₁ − y₂)²).',
 'multichain_contacts': 'Count displayed edges where chain(i) differs from chain(j), or matches the specified chain.',
 'interaction_arcs': 'Count displayed edges by interaction class or distinct endpoint residues.',
 'alternative_folds': 'Shared pairs = |A ∩ B|; changed pairs = |A △ B|.',
}
REPORTED = [('Claude',84,99),('GPT',87,93),('Gemini',86,99)]

def label(f): return FAMILIES.get(f, (f.replace('_',' ').title(),))[0]
def norm(x):
 s=unicodedata.normalize('NFKC',str(x)).strip().casefold().replace('−','-')
 s=re.sub(r'^\s*answer\s*:\s*','',s).strip().rstrip('.')
 s=re.sub(r'^\*\*|\*\*$','',s).strip()
 if re.fullmatch(r'[+-]?\d+(?:\s*/\s*\d+|\.\d+)?',s):
  try: return str(Fraction(s.replace(' ','')))
  except (ValueError,ZeroDivisionError): pass
 m=re.fullmatch(r'\(?\s*(\d+)\s*,\s*(\d+)\s*\)?',s)
 if m: return ','.join(m.groups())
 return ' '.join(s.split())

class Dataset:
 def __init__(self, source):
  self.source=Path(source)
  self.zipped=self.source.is_file()
  self.summary=self.read_json('summary.json')
  self.config=self.read_json('config.json')
  self.tasks=self.read_jsonl('tasks.jsonl')
  self.assets=self.read_json('assets.json')
  self.certificates={t['task_id']:t for t in self.read_jsonl('certificates.jsonl')}
  self.matches=self.read_jsonl('matched_experiments.jsonl')
  self.tests=self.read_json('tests.json')
  self.rejections=self.read_json('rejections.json')
  self.audit=self.read_json('integrity_audit.json',{})
  self.by_id={t['task_id']:t for t in self.tasks}
  self.by_image=defaultdict(list)
  for t in self.tasks: self.by_image[t['image']].append(t)
  self.image_assets={a['image']:a for a in self.assets}
  self.families=[f for f in FAMILIES if any(t['family']==f for t in self.tasks)]
  self.families+=sorted(set(t['family'] for t in self.tasks)-set(self.families))
  self.by_family={f:list(dict.fromkeys(t['image'] for t in self.tasks if t['family']==f)) for f in self.families}
  self.counts=Counter(t['family'] for t in self.tasks)
  assert len(self.by_id)==len(self.tasks), 'Duplicate task IDs'
 def read(self, name):
  if self.zipped:
   with zipfile.ZipFile(self.source) as z: return z.read(name)
  return (self.source/name).read_bytes()
 def read_json(self,name,default=None):
  try: return json.loads(self.read(name))
  except (FileNotFoundError,KeyError):
   if default is not None: return default
   raise
 def read_jsonl(self,name): return [json.loads(s) for s in self.read(name).splitlines() if s.strip()]
 def image(self,name,rejected=False):
  assert name in self.image_assets, 'Unknown image'
  return self.read(('rejected_images/' if rejected else 'images/')+name)
 def thumbnail(self,name,maxsize=700):
  im=Image.open(io.BytesIO(self.image(name))).convert('RGB'); im.thumbnail((maxsize,maxsize),Image.Resampling.LANCZOS)
  out=io.BytesIO(); im.save(out,format='JPEG',quality=88); return out.getvalue()
 def representative(self,f):
  return max(self.by_family[f],key=lambda n:(self.by_image[n][0].get('representation')!='structured',self.image_assets[n]['width']*self.image_assets[n]['height'],len(self.by_image[n])))
 def verify(self,task):
  cert=self.certificates.get(task['task_id'],{}); digest=hashlib.sha256(self.image(task['image'])).hexdigest()
  return dict(image_hash=digest==task['image_sha256']==cert.get('image_sha256'),answer_agreement=str(task['answer'])==str(task['pixel_answer'])==str(cert.get('reference_answer'))==str(cert.get('pixel_answer')),evidence_agreement=cert.get('evidence')==task['evidence'])
 def matched_pairs(self):
  out=[]
  for g in self.matches:
   ts=[self.by_id[i] for i in g['tasks']]
   for size in sorted(set(t.get('resolution') for t in ts),reverse=True):
    d=next((t for t in ts if t.get('resolution')==size and t.get('representation')=='direct'),None)
    s=next((t for t in ts if t.get('resolution')==size and t.get('representation')=='structured'),None)
    if d and s and d['question']==s['question']:out.append((g,d,s))
  return out

def csv_bytes(rows,fields):
 s=io.StringIO();w=csv.DictWriter(s,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows);return s.getvalue().encode('utf-8')

def sample_tasks(ds,limit,split='all'):
 # Balanced round robin across present families; one question per unique image.
 queues=[]
 for f in ds.families:
  ts=[t for t in ds.tasks if t['family']==f and (split=='all' or t['split']==split)]
  unique={}
  for t in sorted(ts,key=lambda t:(t.get('representation')=='structured',-ds.image_assets[t['image']]['width']*ds.image_assets[t['image']]['height'],hashlib.sha256(t['task_id'].encode()).hexdigest())):
   unique.setdefault(t['image'],t)
  queues.append(iter(unique.values()))
 result=[]
 while queues and len(result)<limit:
  active=[]
  for q in queues:
   t=next(q,None)
   if t is not None:
    result.append(t);active.append(q)
    if len(result)>=limit:break
  queues=active
 return result

def prompt_pack(ds,tasks):
 b=io.BytesIO();fields=['task_id','image','family','question','split'];rows=[dict(t,image='images/'+t['image']) for t in tasks]
 with zipfile.ZipFile(b,'w',zipfile.ZIP_DEFLATED) as z:
  for t in tasks:z.writestr('images/'+t['image'],ds.image(t['image']))
  z.writestr('questions.csv',csv_bytes(rows,fields));z.writestr('predictions_template.csv',csv_bytes([dict(task_id=t['task_id'],prediction='') for t in tasks],['task_id','prediction']))
  z.writestr('README.txt','Give each model only its image and question. Record one short answer per task ID. Do not provide answer keys or source graphs.\n')
 return b.getvalue()

def score_predictions(ds,raw,expected_ids=None):
 reader=csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
 if not reader.fieldnames or not {'task_id','prediction'}<=set(reader.fieldnames):raise ValueError('CSV needs task_id and prediction columns.')
 pred={}
 for r in reader:
  k=(r.get('task_id') or '').strip()
  if k in pred:raise ValueError('Duplicate task ID: '+k)
  if k not in ds.by_id:raise ValueError('Unknown task ID: '+k)
  pred[k]=(r.get('prediction') or '').strip()
 ids=list(expected_ids) if expected_ids is not None else list(pred)
 if set(pred)-set(ids):raise ValueError('Predictions contain IDs outside selected evaluation set.')
 if not ids:raise ValueError('No tasks to score.')
 rows=[]
 for k in ids:
  t=ds.by_id[k];p=pred.get(k,'');rows.append(dict(task_id=k,image=t['image'],family=t['family'],operation=t['operation'],question=t['question'],expected=str(t['answer']),prediction=p,correct=bool(p) and norm(p)==norm(t['answer']),missing=not bool(p)))
 return rows

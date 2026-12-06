"""Backend and application-data tests. Run from the repo root with python -m unittest discover -s tests -p test_studio.py."""
import csv,hashlib,io,json,unittest,zipfile
from pathlib import Path
from studio.data import Dataset,sample_tasks,prompt_pack,score_predictions,csv_bytes,norm
ROOT=Path(__file__).resolve().parents[1]
class StudioTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.ds=Dataset(ROOT/'studio_data/reference.zip')
 def test_reference(self):
  d=self.ds;self.assertEqual((len(d.assets),len(d.by_image),len(d.tasks),len(d.families)),(600,443,4509,15));self.assertEqual(len(d.matches),901);self.assertEqual(len(d.matched_pairs()),1076)
  for n,ts in d.by_image.items():self.assertEqual(hashlib.sha256(d.image(n)).hexdigest(),d.image_assets[n]['sha256'])
  for t in d.tasks:
   c=d.certificates[t['task_id']];self.assertEqual(str(t['answer']),str(t['pixel_answer']));self.assertEqual(str(c['reference_answer']),str(c['pixel_answer']));self.assertEqual(c['evidence'],t['evidence']);self.assertEqual(c['image_sha256'],t['image_sha256'])
 def test_pair_contract(self):
  for g,d,s in self.ds.matched_pairs():
   self.assertEqual((d['world'],d['group'],d['operation'],d['question'],d['answer'],d['resolution']),(s['world'],s['group'],s['operation'],s['question'],s['answer'],s['resolution']))
 def test_export_and_scoring(self):
  d=self.ds;ts=sample_tasks(d,20);self.assertEqual(len(ts),20);self.assertEqual(len({t['image'] for t in ts}),20);self.assertEqual(len({t['family'] for t in ts}),15)
  with zipfile.ZipFile(io.BytesIO(prompt_pack(d,ts))) as z:
   self.assertEqual(len([n for n in z.namelist() if n.startswith('images/')]),20)
   rows=list(csv.DictReader(io.StringIO(z.read('questions.csv').decode())));self.assertTrue(all('answer' not in r and 'pixel_answer' not in r for r in rows));self.assertEqual({r['task_id'] for r in rows},{t['task_id'] for t in ts})
   for t in ts:self.assertEqual(z.read('images/'+t['image']),d.image(t['image']))
  pred=csv_bytes([dict(task_id=t['task_id'],prediction=t['answer']) for t in ts[:-1]],['task_id','prediction']);r=score_predictions(d,pred,[t['task_id'] for t in ts]);self.assertEqual(sum(t['correct'] for t in r),19);self.assertEqual(sum(t['missing'] for t in r),1)
 def test_normalization_and_invalid_input(self):
  self.assertEqual(norm('Answer: 2/4.'),norm('0.5'));self.assertEqual(norm('(5, 112)'),norm('5,112'));self.assertEqual(norm('−1'),norm('-1'))
  with self.assertRaises(ValueError):score_predictions(self.ds,b'task_id,prediction\nunknown,1\n')
 def test_replay_operations(self):
  from studio.replay import replay,SUPPORTED
  d=self.ds;seen=set()
  for t in d.tasks:
   f=t['family'];key=(f,t['operation'])
   if f not in SUPPORTED or key in seen:continue
   self.assertEqual(norm(replay(d.image(t['image']),t,d.config)),norm(t['answer']),key);seen.add(key)
  self.assertEqual(len(seen),80)
if __name__=='__main__':unittest.main()

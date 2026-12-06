"""Small packaging/scorer checks; not the 961 scientific checks."""
import csv,hashlib,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from score_demo import norm,load,score
class SubmissionTests(unittest.TestCase):
 def test_normalization(self):
  for a,b in [('2/4','1/2'),('(-2)','(-2)'),('Answer: (5, 112)','5,112'),('Purple','purple'),('−1','-1')]:self.assertEqual(norm(a),norm(b))
 def test_demo(self):
  key=load(ROOT/'demo/private/answer_key.csv');p=load(ROOT/'demo/questions.csv');self.assertEqual(len(key),20);self.assertEqual(set(key),set(p));self.assertTrue(all('answer' not in r for r in p.values()))
  for i,r in key.items():self.assertEqual(hashlib.sha256((ROOT/'demo'/p[i]['image']).read_bytes()).hexdigest(),r['image_sha256'])
  self.assertEqual(score(key,{i:{'prediction':r['answer']} for i,r in key.items()})['correct'],20)
 def test_metrics(self):
  s=json.loads((ROOT/'evidence/summary.json').read_text());self.assertEqual(s['accepted_images']+s['rejected_images'],s['candidate_images']);self.assertEqual(sum(s['task_families'].values()),s['verified_tasks']);self.assertEqual(sum(s['accepted_image_families'].values()),s['accepted_images']);self.assertEqual(s['tests_passed'],s['tests_total'])
if __name__=='__main__':unittest.main()

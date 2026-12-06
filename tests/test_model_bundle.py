import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/"src"))
from voiceguard.model_runtime import load_model
from voiceguard.postcall import PostCallAuditor
class ModelBundleTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls): cls.model=load_model(ROOT/"models/voiceguard_text_baseline.json")
 def test_model_classes_and_probabilities(self):
  scores=self.model.predict_proba(["Thank you"])[0]; self.assertEqual(self.model.classes_,["safe","unsafe"]); self.assertAlmostEqual(sum(scores),1.0,places=12); self.assertAlmostEqual(scores[1],0.3165995699141823,places=12)
 def test_checked_in_sample_is_traceable(self):
  call=json.loads((ROOT/"tests/fixtures/call_safe.json").read_text(encoding="utf-8")); result=PostCallAuditor(self.model).audit(call); self.assertEqual(result["call_id"],call["call_id"]); self.assertTrue(result["audit_performed"]); self.assertEqual(result["evaluated_turns"],2); self.assertTrue(all(r["call_id"]==call["call_id"] for r in result["turn_results"]))
 def test_holdout_report_has_both_classes_and_no_overlap(self):
  report=json.loads((ROOT/"docs/benchmarks/nemotron-baseline.json").read_text(encoding="utf-8")); self.assertGreater(report["test_samples"],400); self.assertEqual(report["group_overlap_count"],0); self.assertGreater(report["labels"]["unsafe"]["recall"],.60); self.assertEqual(len(report["confusion_matrix_safe_unsafe"]),2)
 def test_unicode_text_is_supported(self):
  scores=self.model.predict_proba(["Café — thank you 😊"])[0]; self.assertTrue(all(0<=score<=1 for score in scores)); self.assertAlmostEqual(sum(scores),1.0,places=12)
if __name__=="__main__": unittest.main()

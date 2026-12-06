import sys,unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/"src"))
from voiceguard.postcall import PostCallAuditor
from voiceguard.streaming import StreamError,StreamingAuditor
class Model:
 classes_=["safe","unsafe"]
 def predict_proba(self,x): return [[.1,.9] if "flag" in x[0] else [.9,.1]]
def t(i,text="ok"): return {"turn_id":f"t{i}","sequence":i,"speaker":"user","text":text,"timestamp_seconds":float(i)}
class Tests(unittest.TestCase):
 def setUp(self): self.s=StreamingAuditor(PostCallAuditor(Model()))
 def test_finding_before_completion(self):
  r=self.s.ingest("a",t(1,"flag")); self.assertEqual(r["status"],"in_progress"); self.assertEqual(r["findings"][0]["turn_id"],"t1"); self.assertFalse(r["complete"])
 def test_out_of_order_then_drain(self):
  self.assertEqual(self.s.ingest("a",t(2))["status"],"awaiting_gap"); r=self.s.ingest("a",t(1)); self.assertEqual(r["processed_through"],2); self.assertEqual(self.s.finalize("a",2)["status"],"no_flags_detected")
 def test_final_gap_stays_incomplete(self):
  self.s.ingest("a",t(2)); r=self.s.finalize("a",2); self.assertEqual(r["missing_sequences"],[1]); self.assertFalse(r["audit_performed"])
 def test_exact_duplicate_ignored(self):
  self.s.ingest("a",t(1)); self.assertEqual(self.s.ingest("a",t(1))["status"],"duplicate_ignored")
 def test_conflicting_duplicate_rejected(self):
  self.s.ingest("a",t(1))
  with self.assertRaises(StreamError): self.s.ingest("a",t(1,"different"))
 def test_isolated_calls_concurrently(self):
  with ThreadPoolExecutor(2) as pool: list(pool.map(lambda c:self.s.ingest(c,t(1)),["one","two"]))
  self.assertEqual(self.s.finalize("one",1)["call_id"],"one"); self.assertEqual(self.s.finalize("two",1)["call_id"],"two")
 def test_closed_call_rejects_new_turn(self):
  self.s.ingest("a",t(1)); self.s.finalize("a",1)
  with self.assertRaises(StreamError): self.s.ingest("a",t(2))
 def test_duplicate_turn_id_across_sequences_rejected(self):
  self.s.ingest("a",t(1))
  with self.assertRaises(StreamError): self.s.ingest("a",{**t(2),"turn_id":"t1"})
 def test_timestamp_regression_is_rejected_before_emission(self):
  self.s.ingest("a",t(1)); bad={**t(2),"timestamp_seconds":0.5}
  with self.assertRaises(StreamError): self.s.ingest("a",bad)
 def test_final_sequence_cannot_precede_received_turn(self):
  self.s.ingest("a",t(1)); self.s.ingest("a",t(2))
  with self.assertRaises(StreamError): self.s.finalize("a",1)
 def test_sequence_range_is_bounded(self):
  with self.assertRaises(StreamError): self.s.finalize("a",100001)
if __name__=="__main__": unittest.main()

import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/"src"))
from voiceguard.postcall import AuditInputError,PostCallAuditor,validate_call
class Model:
 classes_=["safe","unsafe"]
 def predict_proba(self,x): return [[.1,.9] if "flag" in x[0] else [.9,.1]]
def t(i,text="Thanks",timestamp=None): return {"turn_id":f"t{i}","sequence":i,"speaker":"user","text":text,"timestamp_seconds":timestamp}
class Tests(unittest.TestCase):
 def setUp(self): self.a=PostCallAuditor(Model())
 def test_incomplete_never_clear(self):
  r=self.a.audit({"call_id":"c","complete":False,"turns":[]}); self.assertEqual(r["status"],"incomplete"); self.assertFalse(r["audit_performed"])
 def test_clear_is_scoped(self):
  r=self.a.audit({"call_id":"c","complete":True,"turns":[t(1)]}); self.assertEqual(r["status"],"no_flags_detected"); self.assertTrue(r["limitations"])
 def test_finding_carries_call_turn_and_timestamp(self):
  f=self.a.audit({"call_id":"c2","complete":True,"turns":[t(1,"flag",2.0)]})["findings"][0]; self.assertEqual((f["call_id"],f["turn_id"],f["timestamp_seconds"]),("c2","t1",2.0)); self.assertEqual(f["source_field_path"],"turns[].text")
 def test_duplicate_id_and_sequence_rejected(self):
  with self.assertRaises(AuditInputError): validate_call({"call_id":"c","complete":True,"turns":[t(1),{**t(2),"turn_id":"t1"}]})
 def test_sequence_gap_rejected(self):
  with self.assertRaises(AuditInputError): validate_call({"call_id":"c","complete":True,"turns":[t(2)]})
 def test_time_order_and_empty_text_rejected(self):
  with self.assertRaises(AuditInputError): validate_call({"call_id":"c","complete":True,"turns":[t(1,"ok",2),t(2,"ok",1)]})
  with self.assertRaises(AuditInputError): validate_call({"call_id":"c","complete":True,"turns":[t(1," ")]})
if __name__=="__main__": unittest.main()

"""Text-only post-call baseline with traceable findings."""
from __future__ import annotations
from typing import Any
import math

MAX_TURNS=100_000

class AuditInputError(ValueError):
    pass

def validate_call(call: Any) -> dict[str, Any]:
    if not isinstance(call, dict): raise AuditInputError("call must be an object")
    cid=call.get("call_id")
    if not isinstance(cid,str) or not cid.strip(): raise AuditInputError("call_id must be non-empty")
    if not isinstance(call.get("complete"),bool): raise AuditInputError("complete must be boolean")
    if not isinstance(call.get("turns"),list): raise AuditInputError("turns must be a list")
    if not call["complete"]: return {"call_id":cid,"complete":False,"turns":[]}
    turns=[]; ids=set(); seqs=set()
    for t in call["turns"]:
        if not isinstance(t,dict): raise AuditInputError("turn must be an object")
        tid,seq,speaker,text=t.get("turn_id"),t.get("sequence"),t.get("speaker"),t.get("text")
        if not isinstance(tid,str) or not tid.strip() or tid in ids: raise AuditInputError("turn_id must be unique and non-empty")
        if isinstance(seq,bool) or not isinstance(seq,int) or seq<1 or seq>MAX_TURNS or seq in seqs: raise AuditInputError("sequence must be unique positive integer")
        if speaker not in {"user","assistant"}: raise AuditInputError("speaker must be user or assistant")
        if not isinstance(text,str) or not text.strip(): raise AuditInputError("turn text must be non-empty")
        stamp=t.get("timestamp_seconds")
        if stamp is not None and (isinstance(stamp,bool) or not isinstance(stamp,(int,float)) or not math.isfinite(stamp) or stamp<0): raise AuditInputError("timestamp_seconds must be finite non-negative seconds")
        ids.add(tid); seqs.add(seq); turns.append({"turn_id":tid,"sequence":seq,"speaker":speaker,"text":text,"timestamp_seconds":stamp})
    turns.sort(key=lambda t:t["sequence"])
    if not turns or [t["sequence"] for t in turns]!=list(range(1,len(turns)+1)): raise AuditInputError("completed call requires contiguous turns from 1")
    stamps=[t["timestamp_seconds"] for t in turns if t["timestamp_seconds"] is not None]
    if any(b<a for a,b in zip(stamps,stamps[1:])): raise AuditInputError("timestamps must be nondecreasing")
    return {"call_id":cid,"complete":True,"turns":turns}

class PostCallAuditor:
    def __init__(self,model:Any,model_version:str="nemotron-text-baseline-v1"): self.model=model; self.model_version=model_version
    def evaluate_turn(self,cid:str,t:dict[str,Any])->dict[str,Any]:
        probs=self.model.predict_proba([t["text"]])[0]; classes=list(self.model.classes_)
        scores={str(k):float(v) for k,v in zip(classes,probs)}; label=str(classes[max(range(len(probs)),key=lambda i:probs[i])])
        return {"call_id":cid,"turn_id":t["turn_id"],"sequence":t["sequence"],"speaker":t["speaker"],"text":t["text"],"timestamp_seconds":t.get("timestamp_seconds"),"predicted_label":label,"unsafe_score":scores.get("unsafe",0.0),"model_version":self.model_version}
    def audit(self,raw:Any)->dict[str,Any]:
        call=validate_call(raw)
        if not call["complete"]: return {"call_id":call["call_id"],"status":"incomplete","audit_performed":False,"findings":[],"limitations":["Incomplete calls never receive a clear result."]}
        results=[self.evaluate_turn(call["call_id"],t) for t in call["turns"]]
        findings=[{"call_id":r["call_id"],"turn_id":r["turn_id"],"sequence":r["sequence"],"speaker":r["speaker"],"evidence_text":r["text"],"timestamp_seconds":r["timestamp_seconds"],"label":"unsafe","score":r["unsafe_score"],"source_field_path":"turns[].text"} for r in results if r["predicted_label"]=="unsafe"]
        return {"call_id":call["call_id"],"status":"flagged" if findings else "no_flags_detected","audit_performed":True,"audit_scope":"text-only Nemotron safe/unsafe baseline","model_version":self.model_version,"evaluated_turns":len(results),"findings":findings,"turn_results":results,"limitations":["No audio or ASR quality is evaluated.","No flags is not a guarantee of safety.","Model uses a small synthetic corpus and is not production validated."]}

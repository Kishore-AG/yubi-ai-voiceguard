"""In-memory incremental adapter with per-call isolation and gap buffering."""
from __future__ import annotations
from threading import RLock
from typing import Any
from .postcall import PostCallAuditor, validate_call
MAX_SEQUENCE=100_000
class StreamError(ValueError): pass
class _State:
    def __init__(self): self.next=1; self.pending={}; self.processed={}; self.turn_ids={}; self.turns=[]; self.last_timestamp=None; self.finalized=False
class StreamingAuditor:
    def __init__(self,auditor:PostCallAuditor,max_pending:int=128):
        if isinstance(max_pending,bool) or not isinstance(max_pending,int) or max_pending<1: raise ValueError("max_pending must be a positive integer")
        self.auditor=auditor; self.max_pending=max_pending; self._states={}; self._lock=RLock()
    def ingest(self,call_id:str,turn:dict[str,Any])->dict[str,Any]:
        if not isinstance(call_id,str) or not call_id.strip(): raise StreamError("call_id must be non-empty")
        if not isinstance(turn,dict): raise StreamError("turn must be object")
        seq=turn.get("sequence")
        if isinstance(seq,bool) or not isinstance(seq,int) or seq<1 or seq>MAX_SEQUENCE: raise StreamError("sequence is outside supported range")
        normalized=dict(turn); normalized["sequence"]=1
        normalized=validate_call({"call_id":call_id,"complete":True,"turns":[normalized]})["turns"][0]; normalized["sequence"]=seq
        with self._lock:
            s=self._states.setdefault(call_id,_State())
            if s.finalized: raise StreamError("call is finalized")
            if seq<s.next:
                if s.processed.get(seq)==normalized: return {"call_id":call_id,"status":"duplicate_ignored","processed_through":s.next-1,"findings":[]}
                raise StreamError("conflicting duplicate sequence")
            if seq in s.pending:
                if s.pending[seq]==normalized: return {"call_id":call_id,"status":"duplicate_ignored","processed_through":s.next-1,"findings":[]}
                raise StreamError("conflicting duplicate sequence")
            tid=normalized["turn_id"]
            if tid in s.turn_ids: raise StreamError("turn_id is already used by another sequence")
            if len(s.pending)>=self.max_pending: raise StreamError("pending buffer limit exceeded")
            s.pending[seq]=normalized; s.turn_ids[tid]=seq
            # Validate the newly contiguous prefix transactionally before emitting findings.
            ready=[]; cursor=s.last_timestamp; n=s.next
            while n in s.pending:
                item=s.pending[n]; stamp=item.get("timestamp_seconds")
                if stamp is not None and cursor is not None and stamp<cursor: raise StreamError("timestamps must be nondecreasing by sequence")
                if stamp is not None: cursor=stamp
                ready.append(item); n+=1
            findings=[]
            for item in ready:
                s.pending.pop(item["sequence"]); s.processed[item["sequence"]]=item; s.turns.append(item); s.next+=1
                if item.get("timestamp_seconds") is not None: s.last_timestamp=item["timestamp_seconds"]
                result=self.auditor.evaluate_turn(call_id,item)
                if result["predicted_label"]=="unsafe": findings.append({"call_id":call_id,"turn_id":item["turn_id"],"sequence":item["sequence"],"label":"unsafe","score":result["unsafe_score"],"source_field_path":"turns[].text"})
            return {"call_id":call_id,"status":"awaiting_gap" if s.pending else "in_progress","complete":False,"audit_performed":bool(s.turns),"processed_through":s.next-1,"next_expected_sequence":s.next,"pending_sequences":sorted(s.pending),"findings":findings}
    def finalize(self,call_id:str,final_sequence:int)->dict[str,Any]:
        if isinstance(final_sequence,bool) or not isinstance(final_sequence,int) or final_sequence<1 or final_sequence>MAX_SEQUENCE: raise StreamError("final_sequence is outside supported range")
        with self._lock:
            s=self._states.get(call_id)
            if s is None: return {"call_id":call_id,"status":"incomplete","audit_performed":False,"missing_sequences":list(range(1,final_sequence+1))}
            if any(n>final_sequence for n in s.processed) or any(n>final_sequence for n in s.pending): raise StreamError("final sequence precedes a received turn")
            missing=[n for n in range(1,final_sequence+1) if n not in s.processed and n not in s.pending]
            if missing or s.pending: return {"call_id":call_id,"status":"incomplete","audit_performed":False,"missing_sequences":missing,"buffered_sequences":sorted(s.pending),"findings":[]}
            if s.finalized: raise StreamError("call already finalized")
            s.finalized=True
            return self.auditor.audit({"call_id":call_id,"complete":True,"turns":s.turns})

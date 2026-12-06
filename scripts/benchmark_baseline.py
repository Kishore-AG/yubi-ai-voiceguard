"""Local serial throughput baseline; not a concurrency or audio benchmark."""
import json,statistics,time
from pathlib import Path
from voiceguard.model_runtime import load_model
from voiceguard.postcall import PostCallAuditor
ROOT=Path(__file__).resolve().parents[1]
def percentile(values,p): return sorted(values)[min(len(values)-1,int((len(values)-1)*p))]
def main():
 model=load_model(ROOT/"models/voiceguard_text_baseline.json"); auditor=PostCallAuditor(model); words=["Thank you for helping me today.","Could you explain the account balance?","I need to update my appointment.","Please repeat the delivery information."]
 results={"environment":{"python":__import__('sys').version.split()[0],"platform":__import__('platform').platform()},"assumptions":{"turns_per_call":2,"audio":False,"concurrency":1,"input":"short synthetic neutral text","daily_target_calls":100000,"average_calls_per_second":100000/86400},"runs":[]}
 for count in (1000,10000):
  times=[]; start=time.perf_counter()
  for i in range(count):
   call={"call_id":f"bench-{i}","complete":True,"turns":[{"turn_id":"u","sequence":1,"speaker":"user","text":words[i%len(words)],"timestamp_seconds":0.0},{"turn_id":"a","sequence":2,"speaker":"assistant","text":words[(i+1)%len(words)],"timestamp_seconds":1.0}]}
   t=time.perf_counter(); auditor.audit(call); times.append(time.perf_counter()-t)
  elapsed=time.perf_counter()-start; results["runs"].append({"calls":count,"turns":count*2,"elapsed_seconds":round(elapsed,4),"calls_per_second":round(count/elapsed,2),"call_latency_ms_p50":round(percentile(times,.50)*1000,3),"call_latency_ms_p95":round(percentile(times,.95)*1000,3),"call_latency_ms_max":round(max(times)*1000,3),"target_average_calls_per_second":round(100000/86400,3),"ten_x_average_target_calls_per_second":round(100000/8640,3)})
 out=ROOT/"docs/benchmarks/runtime-baseline.json"; out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(results,indent=2)+"\n",encoding="utf-8"); print(json.dumps(results,indent=2))
if __name__=="__main__": main()

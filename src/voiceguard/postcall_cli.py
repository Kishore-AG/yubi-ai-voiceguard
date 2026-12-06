"""Run a completed call through the versioned text baseline."""
import argparse,json
from pathlib import Path
from .model_runtime import load_model
from .postcall import PostCallAuditor
ROOT=Path(__file__).resolve().parents[2]
def main(argv=None):
 p=argparse.ArgumentParser(); p.add_argument("--call",type=Path,default=ROOT/"tests/fixtures/call_safe.json"); p.add_argument("--model",type=Path,default=ROOT/"models/voiceguard_text_baseline.json"); a=p.parse_args(argv)
 with a.call.open(encoding="utf-8") as f: call=json.load(f)
 result=PostCallAuditor(load_model(a.model)).audit(call); print(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)); return 0
if __name__=="__main__": raise SystemExit(main())

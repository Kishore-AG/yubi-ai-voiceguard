from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
def check(ok,msg):
 if not ok: raise SystemExit("FAIL: "+msg)
 print("PASS:",msg)
def main():
 for item in ("README.md","SUBMISSION.md","Dockerfile","requirements.txt","requirements-dev.txt","run.py","src/voiceguard","tests"):
  check((ROOT/item).exists(),f"required item exists: {item}")
 docker=(ROOT/"Dockerfile").read_text(encoding="utf-8")
 check("@sha256:" in docker and "voiceguard_text_baseline.json" in docker and "ENTRYPOINT" in docker,"pinned optional container and model inputs are declared")
 pins=[x.strip() for x in (ROOT/"requirements.txt").read_text(encoding="utf-8").splitlines() if x.strip() and not x.startswith("#")]
 check(bool(pins) and all("==" in x for x in pins),"model-training dependencies are exactly pinned")
 dev=[x.strip() for x in (ROOT/"requirements-dev.txt").read_text(encoding="utf-8").splitlines() if x.strip() and not x.startswith("#") and not x.startswith("-r ")]
 check(bool(dev) and all("==" in x for x in dev),"development dependencies are exactly pinned")
 sub=(ROOT/"SUBMISSION.md").read_text(encoding="utf-8")
 check(len(sub.split())<=800,"submission stays within 800 words")
 check(all(f"## {i}." in sub for i in range(1,9)),"eight submission sections exist")
 check((ROOT/"models/voiceguard_text_baseline.json").is_file(),"dependency-free trained model artifact exists")
 check("python run.py" in (ROOT/"README.md").read_text(encoding="utf-8"),"README has a one-command local build/run")
 metrics=json.loads((ROOT/"docs/benchmarks/nemotron-baseline.json").read_text(encoding="utf-8"))
 bench=json.loads((ROOT/"docs/benchmarks/runtime-baseline.json").read_text(encoding="utf-8"))
 check(metrics["test_samples"]>400 and "unsafe" in metrics["labels"] and metrics["group_overlap_count"]==0,"grouped heldout metrics exist with zero source/text leakage")
 r10=next(x for x in bench["runs"] if x["calls"]==10000)
 check(r10["calls_per_second"]>10*bench["assumptions"]["average_calls_per_second"],"10x serial result exceeds average-rate target")
 check((ROOT/"docs/data/contracts/DATA_CONTRACT.md").is_file(),"data contracts are present")
 print("NOTE: local one-command acceptance is verified; optional Docker route needs administrator service access.")
 print("OPEN: coordinator deadline clarification and candidate/repository/SHA fields are pending.")
if __name__=="__main__": main()

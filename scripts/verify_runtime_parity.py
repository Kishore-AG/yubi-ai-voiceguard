"""Check dependency-free inference against the pinned sklearn reference."""
import csv,sys
from pathlib import Path
import joblib
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/"src"))
from voiceguard.model_runtime import load_model
pipe=joblib.load(ROOT/"models/voiceguard_text_baseline.joblib"); runtime=load_model(ROOT/"models/voiceguard_text_baseline.json")
texts=[]
with (ROOT/"notebooks/data/voiceguard/nemotron/metadata.csv").open(newline="",encoding="utf-8") as f:
 for row in csv.DictReader(f):
  for text in (row.get("prompt"),row.get("response")):
   if text: texts.append(text)
reference=pipe.predict_proba(texts); actual=runtime.predict_proba(texts); error=max(abs(float(a)-float(b)) for x,y in zip(reference,actual) for a,b in zip(x,y))
print(f"compared={len(texts)} max_probability_error={error:.12g}")
if error>1e-10: raise SystemExit("runtime parity check failed")

"""Export the fitted sklearn pipeline into a stdlib-only runtime bundle."""
import json,joblib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
pipeline=joblib.load(root/"models/voiceguard_text_baseline.joblib")
vectorizer=pipeline.named_steps["tfidfvectorizer"]; classifier=pipeline.named_steps["logisticregression"]
vocabulary=vectorizer.vocabulary_; idf=vectorizer.idf_.tolist(); weights=classifier.coef_[0].tolist()
model={"format":"voiceguard_tfidf_logistic_v1","classes":[str(x) for x in classifier.classes_],"vocabulary":{str(term):int(index) for term,index in vocabulary.items()},"idf":idf,"coefficients":weights,"intercept":float(classifier.intercept_[0]),"config":{"token_pattern":r"(?u)\b\w\w+\b","lowercase":True,"strip_accents":"unicode","ngram_range":[1,2],"norm":"l2","sublinear_tf":False},"training":{"dataset":"Nemotron metadata.csv","sklearn_version":__import__("sklearn").__version__}}
out=root/"models/voiceguard_text_baseline.json"; out.write_text(json.dumps(model,separators=(",",":"))+"\n",encoding="utf-8")
print(f"exported {len(vocabulary)} features to {out} ({out.stat().st_size} bytes)")

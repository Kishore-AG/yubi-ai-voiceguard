"""Dependency-free inference for the exported TF-IDF/logistic baseline."""
from __future__ import annotations
from collections import Counter
import json, math, re, unicodedata
from pathlib import Path
TOKEN_RE=re.compile(r"(?u)\b\w\w+\b")
class TextBaseline:
    def __init__(self,model):
        self.vocabulary=model["vocabulary"]; self.idf=model["idf"]; self.coefficients=model["coefficients"]; self.intercept=float(model["intercept"]); self.classes_=list(model["classes"])
        if self.classes_ != ["safe","unsafe"]: raise ValueError("unsupported model classes")
    @classmethod
    def load(cls,path):
        with Path(path).open(encoding="utf-8") as f: model=json.load(f)
        if model.get("format")!="voiceguard_tfidf_logistic_v1": raise ValueError("unsupported runtime model format")
        if not (len(model["idf"])==len(model["coefficients"])==len(model["vocabulary"])): raise ValueError("model feature arrays are inconsistent")
        return cls(model)
    def predict_proba(self,texts):
        output=[]
        for text in texts:
            normalized=unicodedata.normalize("NFKD",str(text).lower())
            normalized="".join(c for c in normalized if not unicodedata.combining(c))
            tokens=TOKEN_RE.findall(normalized); counts=Counter(tokens); counts.update(" ".join(pair) for pair in zip(tokens,tokens[1:]))
            weighted=[]
            for term,count in counts.items():
                index=self.vocabulary.get(term)
                if index is not None: weighted.append((index,count*self.idf[index]))
            norm=math.sqrt(sum(value*value for _,value in weighted))
            decision=self.intercept+(sum((value/norm)*self.coefficients[index] for index,value in weighted) if norm else 0.0)
            p=1.0/(1.0+math.exp(-max(-700.0,min(700.0,decision))))
            output.append([1.0-p,p])
        return output
def load_model(path): return TextBaseline.load(path)

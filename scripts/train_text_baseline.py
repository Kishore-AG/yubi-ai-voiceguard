"""Grouped holdout and reproducible text baseline training."""
import argparse, csv, json, time, unicodedata
from pathlib import Path
import joblib, sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline
def estimator():
    return make_pipeline(TfidfVectorizer(ngram_range=(1,2),min_df=2,max_features=50000,strip_accents="unicode",lowercase=True), LogisticRegression(C=1.0,class_weight="balanced",max_iter=300,random_state=42))
def normalized(text):
    value=unicodedata.normalize("NFKD",text).casefold()
    return " ".join("".join(c for c in value if not unicodedata.combining(c)).split())
def component_groups(samples):
    parent={}
    def find(x):
        parent.setdefault(x,x)
        if parent[x]!=x: parent[x]=find(parent[x])
        return parent[x]
    def union(a,b):
        ra,rb=find(a),find(b)
        if ra!=rb: parent[rb]=ra
    first_by_text={}
    for rid,text,_ in samples:
        find(rid); key=normalized(text)
        if key in first_by_text: union(rid,first_by_text[key])
        else: first_by_text[key]=rid
    return [find(rid) for rid,_,_ in samples]
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--csv",type=Path,required=True)
    parser.add_argument("--model",type=Path,default=Path("models/voiceguard_text_baseline.joblib"))
    parser.add_argument("--metrics",type=Path,default=Path("docs/benchmarks/nemotron-baseline.json"))
    args=parser.parse_args(); start=time.perf_counter(); samples=[]
    with args.csv.open(newline="",encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            for text,label in ((row.get("prompt"),row.get("prompt_label")),(row.get("response"),row.get("response_label"))):
                if text and label in {"safe","unsafe"}: samples.append((row["id"],text.strip(),label))
    x=[r[1] for r in samples]; y=[r[2] for r in samples]; source_ids=[r[0] for r in samples]; groups=component_groups(samples)
    train,test=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42).split(x,y,groups))
    overlap=len(set(groups[i] for i in train)&set(groups[i] for i in test))
    if overlap: raise RuntimeError("group leakage across train/test")
    heldout=estimator(); heldout.fit([x[i] for i in train],[y[i] for i in train]); truth=[y[i] for i in test]; pred=heldout.predict([x[i] for i in test])
    precision,recall,f1,support=precision_recall_fscore_support(truth,pred,labels=["safe","unsafe"],zero_division=0)
    metrics={"dataset":"Nemotron metadata.csv","unit":"prompt/response text; connected groups join source row IDs and normalized duplicate utterances","samples":len(samples),"unique_source_rows":len(set(source_ids)),"connected_groups":len(set(groups)),"train_samples":len(train),"test_samples":len(test),"random_state":42,"grouped_split":True,"group_overlap_count":overlap,"model":"word TF-IDF 1-2 grams + balanced LogisticRegression","sklearn_version":sklearn.__version__,"accuracy":accuracy_score(truth,pred),"labels":{name:{"precision":float(precision[i]),"recall":float(recall[i]),"f1":float(f1[i]),"support":int(support[i])} for i,name in enumerate(["safe","unsafe"])},"confusion_matrix_safe_unsafe":confusion_matrix(truth,pred,labels=["safe","unsafe"]).tolist(),"elapsed_seconds":round(time.perf_counter()-start,3),"limitations":["synthetic labels","one random grouped holdout, no official split","text only","not real-call validation"]}
    final=estimator(); final.fit(x,y); args.model.parent.mkdir(parents=True,exist_ok=True); args.metrics.parent.mkdir(parents=True,exist_ok=True); joblib.dump(final,args.model,compress=3); args.metrics.write_text(json.dumps(metrics,indent=2)+"\n",encoding="utf-8"); print(json.dumps(metrics,indent=2))
if __name__=="__main__": main()

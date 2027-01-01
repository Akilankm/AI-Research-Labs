"""Evaluate ranking and selection from identical model scores on fixed dev/test splits."""
import json,math
from fixtures import DEV,TEST

def policy(groups,threshold=None):
    counts=dict(tp=0,fp=0,fn=0,answerable=0,unanswerable=0,answered=0,correct_abstentions=0,answerable_with_support=0,all_negative_answered=0,top1_correct_answerable=0)
    rr=[]
    for g in groups:
        labels=g["labels"];scores=g["scores"]; ranked=sorted(range(len(scores)),key=lambda j:(-scores[j],j)); actual={j for j,y in enumerate(labels) if y}
        selected={ranked[0]} if threshold is None else {j for j,x in enumerate(scores) if x>=threshold}
        counts["tp"]+=len(actual&selected);counts["fp"]+=len(selected-actual);counts["fn"]+=len(actual-selected);counts["answered"]+=bool(selected)
        if actual:
            counts["answerable"]+=1;counts["answerable_with_support"]+=bool(actual&selected)
            counts["top1_correct_answerable"]+=ranked[0] in actual
            rr.append(1/(next(i for i,j in enumerate(ranked) if j in actual)+1))
        else:
            counts["unanswerable"]+=1;counts["correct_abstentions"]+=not selected;counts["all_negative_answered"]+=bool(selected)
    tp,fp,fn=counts["tp"],counts["fp"],counts["fn"]
    counts["document_f1"]=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0.0
    counts["mrr_answerable"]=sum(rr)/len(rr) if rr else None
    return counts

def calibrate(dev):
    # Predetermined selection rule: maximize micro document F1 on dev only; conservative higher cutoff tie-break.
    thresholds={0.0,0.5,1.0,math.nextafter(1.,2.)}
    thresholds.update(x for g in dev for x in g["scores"])
    t=max(thresholds,key=lambda t:(policy(dev,t)["document_f1"],t))
    return t,policy(dev,t)

def evaluate(dev,test):
    threshold,dev_result=calibrate(dev)
    return {"dev_threshold":threshold,"dev_selection":dev_result,"test":{"forced_top1":policy(test),"fixed_0.5":policy(test,0.5),"dev_calibrated":policy(test,threshold)}}

if __name__=="__main__":
    raise SystemExit("Run score.py for actual model scoring.")

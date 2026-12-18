"""Pre-declared model comparison. No holdout-driven model selection."""
import math,statistics
from .data import FEATURES,require
MODELS=("persistence","drift","ridge","rf")
PARAMS={"ridge":{"alpha":1.0},"rf":{"n_estimators":128,"max_depth":5,"min_samples_leaf":3}}
SEED=271218
def clip(v):
    require(math.isfinite(v),"Nonfinite predicted value")
    return max(0.,min(100.,v))
def baseline(rows,method):
    require(method in ("persistence","drift"),"Invalid baseline")
    return [float(r["lag1"] if method=="persistence" else r["lag1"]+(r["lag1"]-r["lag2"])) for r in rows]
def make_predictions(rows,method,values):
    require(len(rows)==len(values),"Prediction count mismatch")
    return [{"iso3":r["iso3"],"target_year":r["target_year"],"split":r["split"],"method":method,"actual":float(r["target"]),"raw_prediction":float(v),"prediction":clip(float(v))} for r,v in zip(rows,values)]
def metrics(rows):
    require(bool(rows),"Empty evaluation")
    es=[r["prediction"]-r["actual"] for r in rows]
    groups={}
    for r,e in zip(rows,es):groups.setdefault(r["iso3"],[]).append(abs(e))
    return {"n":len(rows),"countries":len(groups),"mae_pp":statistics.fmean(abs(e) for e in es),"rmse_pp":math.sqrt(statistics.fmean(e*e for e in es)),"bias_pp":statistics.fmean(es),"macro_country_mae_pp":statistics.fmean(statistics.fmean(x) for x in groups.values())}
def ranking(rows,methods):
    return {m:metrics([r for r in rows if r["method"]==m]) for m in methods}
def select(report,methods):
    # MAE on validation only. Deterministic fixed priority resolves equal MAE.
    return min(methods,key=lambda m:(report[m]["mae_pp"],MODELS.index(m)))
class PyCaretEngine:
    """Use actual PyCaret RegressionExperiment; no automatic tuning/CV."""
    def __init__(self,train,eval_rows):
        from importlib.metadata import version
        require(version("pycaret")=="3.3.2","Expected pinned PyCaret 3.3.2")
        import pandas as pd
        from pycaret.regression import RegressionExperiment
        import numpy as np
        self.np=np;self.exp=RegressionExperiment()
        frame=pd.DataFrame([{k:r[k] for k in FEATURES}|{"target":r["target"]} for r in train],columns=[*FEATURES,"target"])
        # PyCaret receives ONLY the training window (including validation only at final refit).
        # Its internal split is a fitting convenience; internal metrics are discarded.
        self.eval=pd.DataFrame([{k:r[k] for k in FEATURES} for r in eval_rows],columns=FEATURES)
        self.exp.setup(data=frame,target="target",train_size=0.8,preprocess=False,index=False,
            session_id=SEED,data_split_shuffle=False,fold_shuffle=False,fold=2,n_jobs=1,use_gpu=False,
            html=False,verbose=False,system_log=False,log_experiment=False,memory=False)
        combined=pd.concat([self.exp.get_config("X_train"),self.exp.get_config("X_test")])
        require(len(combined)==len(train) and np.allclose(combined[list(FEATURES)].to_numpy(),frame[list(FEATURES)].to_numpy(),rtol=0,atol=1e-5),"PyCaret internal split mismatch")
        y=pd.concat([self.exp.get_config("y_train"),self.exp.get_config("y_test")])
        require(np.allclose(y.to_numpy(),frame["target"].to_numpy(),rtol=0,atol=1e-5),"PyCaret target mismatch")
    def predict(self,method):
        starter=self.exp.create_model(method,cross_validation=False,verbose=False,**PARAMS[method])
        # Finalize on all rows supplied to setup, never external evaluation labels.
        model=self.exp.finalize_model(starter)
        prediction=self.exp.predict_model(model,data=self.eval.copy(),round=12,verbose=False)
        require("prediction_label" in prediction.columns and len(prediction)==len(self.eval),"PyCaret prediction output mismatch")
        require(self.np.allclose(prediction[list(FEATURES)].to_numpy(),self.eval.to_numpy(),rtol=0,atol=1e-5),"Prediction row order mismatch")
        return prediction["prediction_label"].astype(float).tolist()

def evaluate(parts,engine_factory=PyCaretEngine):
    training,validation,test=(parts[x] for x in ("train","validation","test"))
    val=[]
    for m in MODELS[:2]:val+=make_predictions(validation,m,baseline(validation,m))
    engine=engine_factory(training,validation)
    for m in MODELS[2:]:val+=make_predictions(validation,m,engine.predict(m))
    vm=ranking(val,MODELS);ml=select(vm,MODELS[2:]);winner=select(vm,MODELS)
    # Lock all choices before evaluating held-out target years. Refit chosen ML
    # once on training+validation; never fit or retune on test targets.
    test_pred=[]
    for m in MODELS[:2]:test_pred+=make_predictions(test,m,baseline(test,m))
    final=engine_factory(training+validation,test)
    test_pred+=make_predictions(test,ml,final.predict(ml))
    tm=ranking(test_pred,[*MODELS[:2],ml])
    return val,test_pred,{"validation":vm,"selected_ml":ml,"selected_overall_validation":winner,"test":tm,"test_ml_minus_persistence_mae_pp":tm[ml]["mae_pp"]-tm["persistence"]["mae_pp"]}

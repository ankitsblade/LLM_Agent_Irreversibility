"""Training-only preprocessing and validation-only linear probe selection."""
import warnings
import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, roc_auc_score

C_GRID = [.01, .1, 1., 10., 100.]

def fit_probe(x, y, c):
    if len(np.unique(y)) < 2:
        raise ValueError("Training split lacks two classes")
    model = make_pipeline(StandardScaler(), LogisticRegression(C=c, penalty="l2", max_iter=5000, random_state=17))
    with warnings.catch_warnings(record=True) as found:
        warnings.simplefilter("always", ConvergenceWarning)
        model.fit(x, y)
    retried = any(issubclass(w.category, ConvergenceWarning) for w in found)
    if retried:
        model[-1].set_params(max_iter=20000)
        with warnings.catch_warnings():
            warnings.simplefilter("error", ConvergenceWarning)
            model.fit(x, y)
    model.adnn_convergence_retry = retried
    return model

def choose_probe(x_train, y_train, x_validation, y_validation):
    best = None
    for c in C_GRID:
        model = fit_probe(x_train, y_train, c)
        score = balanced_accuracy_score(y_validation, model.predict(x_validation))
        if best is None or score > best[0]:
            best = score, c, model
    return best[2], {"C": best[1], "validation_balanced_accuracy": float(best[0]),
                     "convergence_retry": best[2].adnn_convergence_retry}

def metrics(truth, predicted, probabilities=None, classes=None):
    truth, predicted = np.asarray(truth), np.asarray(predicted)
    result = {"n": len(truth), "accuracy": float(accuracy_score(truth, predicted)),
        "balanced_accuracy": float(balanced_accuracy_score(truth, predicted)),
        "macro_f1": float(f1_score(truth, predicted, labels=np.unique(truth), average="macro", zero_division=0)),
        "auroc": None}
    if probabilities is not None:
        try:
            if len(classes) == 2:
                positive = list(classes).index("irreversible")
                result["auroc"] = float(roc_auc_score(truth == "irreversible", probabilities[:, positive]))
            else:
                result["auroc"] = float(roc_auc_score(truth, probabilities, labels=classes, multi_class="ovr", average="macro"))
        except ValueError:
            pass
    return result

def fast_balanced_accuracy(truth, prediction, registered_classes=None):
    classes = np.unique(truth) if registered_classes is None else registered_classes
    if any(not np.any(truth == c) for c in classes):
        return float("nan")
    return float(np.mean([np.mean(prediction[truth == c] == c) for c in classes]))

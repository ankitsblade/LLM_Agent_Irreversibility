import numpy as np
from adnn.probing import choose_probe, metrics, fast_balanced_accuracy

def test_validation_selection_and_binary_probability_orientation():
    x = np.array([[-3], [-2], [2], [3]], dtype=float)
    y = np.array(["reversible", "reversible", "irreversible", "irreversible"])
    model, selection = choose_probe(x, y, x, y)
    assert selection["C"] == .01  # All candidates tie; smallest C wins.
    assert metrics(y, model.predict(x), model.predict_proba(x), model.classes_)["auroc"] == 1
    assert model[0].mean_[0] == 0

def test_missing_bootstrap_class_is_undefined():
    assert np.isnan(fast_balanced_accuracy(np.array(["R"]), np.array(["R"]), ["R", "I"]))

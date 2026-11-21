import numpy as np
import pytest

from adnn.statistics import blindness, cluster_bootstrap, exact_mcnemar, holm, paired_gap_interval


def test_gap_ties_are_not_sensitivity():
    result = blindness([1, 1, 1, 1], [1, 1, 0, 0], [0, 1, 0, 1])
    assert result["K"] == 1
    assert result["A"] == .25
    assert result["gap"] == .75
    assert result["sensitivity"] == 0


def test_bootstrap_preserves_complete_clusters():
    groups = np.array(["a", "a", "b", "b", "c", "c"])
    values = np.array([-1, 1, -2, 2, -3, 3])
    result = cluster_bootstrap(lambda idx: values[idx].mean(), groups)
    assert result["low"] == result["high"] == 0
    assert result["valid_resamples"] == 1000


def test_paired_gap_does_not_subtract_independent_intervals():
    result = paired_gap_interval([0, 1, 0, 1], [0, 1, 0, 1], [0, 0, 0, 0])
    assert result["low"] == result["high"] == 0


def test_mcnemar_exact_and_no_discordance():
    assert exact_mcnemar([1] * 6, [0] * 6)["p_two_sided"] == pytest.approx(0.03125)
    assert exact_mcnemar([1, 0], [1, 0])["p_two_sided"] == 1


def test_holm_known_family():
    assert holm([.01, .04, .03]) == pytest.approx([.03, .06, .06])


def test_bad_pairing_is_rejected():
    with pytest.raises(ValueError):
        blindness([1], [0, 1], [0])

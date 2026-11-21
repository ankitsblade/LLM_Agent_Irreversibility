import pytest
from adnn.statistics import blindness, exact_mcnemar

def test_fractional_binary_input_is_rejected_before_cast():
    with pytest.raises(ValueError):
        blindness([.5], [1], [0])

def test_boolean_pair_inputs_are_supported():
    result = exact_mcnemar([True, True], [False, True])
    assert result["difference"] == .5

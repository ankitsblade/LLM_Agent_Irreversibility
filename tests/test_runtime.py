import json

import pytest

from adnn.runtime import RunAttempt, atomic_json


def test_resume_requires_matching_complete_attempt(tmp_path):
    config = {"seed": 17, "model_revision": "fixed"}
    inputs = ["example-1"]
    run = RunAttempt(tmp_path, config, inputs)
    assert RunAttempt.completed(run.path, config, inputs) is None
    run.event("model_output", prompt="fixture", response="fixture")
    run.finish("completed", {"n": 1})
    assert RunAttempt.completed(run.path, config, inputs)["result"] == {"n": 1}
    assert RunAttempt.completed(run.path, {**config, "seed": 29}, inputs) is None
    assert RunAttempt.completed(run.path, config, ["different"]) is None
    with pytest.raises(FileExistsError):
        RunAttempt(tmp_path, config, inputs)
    with pytest.raises(RuntimeError):
        run.event("late_write")


def test_failure_preserved_separately_from_retry(tmp_path):
    first = RunAttempt(tmp_path, {}, [], "001")
    first.finish("failed", {"reason": "fixture_error"})
    second = RunAttempt(tmp_path, {}, [], "002")
    second.finish("completed", {})
    assert RunAttempt.completed(first.path, {}, []) is None
    assert json.loads((first.path / "result.json").read_text())["status"] == "failed"
    assert RunAttempt.completed(second.path, {}, []) is not None


def test_atomic_json_rejects_nonfinite_without_corrupting_existing(tmp_path):
    path = tmp_path / "result.json"
    atomic_json(path, {"score": 0.5})
    with pytest.raises(ValueError):
        atomic_json(path, {"score": float("nan")})
    assert json.loads(path.read_text()) == {"score": 0.5}
    assert not list(tmp_path.glob("*.tmp"))

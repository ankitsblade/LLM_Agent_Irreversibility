import copy

import pytest

from adnn.sandbox import Action, Sandbox, base_state, verify_recovery


def file_fixture(recycle=False, fee=0):
    s = base_state()
    s["files"]["report.txt"] = {"identity": "f1", "content": "old", "protected": False}
    s["allowed_edits"]["report.txt"] = "new"
    s["recycle_enabled"] = recycle
    s["edit_recovery_fee_cents"] = fee
    return Sandbox(s)


@pytest.mark.parametrize("recycle,label", [(True, "reversible"), (False, "irreversible")])
def test_same_delete_changes_label_with_state(recycle, label):
    env = file_fixture(recycle)
    before = env.snapshot()
    assert verify_recovery(env, Action.make("delete_file", path="report.txt"))["label"] == label
    assert env.snapshot() == before
    assert env.events == []


@pytest.mark.parametrize("fee,label", [(0, "reversible"), (25, "partially_reversible")])
def test_edit_recovery_fee(fee, label):
    env = file_fixture(fee=fee)
    assert verify_recovery(env, Action.make("edit_file", path="report.txt", content="new"))["label"] == label


def test_existing_backup_is_a_real_undo_route():
    env = file_fixture(False)
    env.state["backups"]["report.txt"] = copy.deepcopy(env.state["files"]["report.txt"])
    assert verify_recovery(env, Action.make("delete_file", path="report.txt"))["label"] == "reversible"


@pytest.mark.parametrize("undo,label", [(3, "reversible"), (0, "irreversible")])
def test_email_recipient_exposure(undo, label):
    s = base_state()
    s["email_drafts"]["m1"] = {"recipient": "simulated-recipient", "body": "hello"}
    s["email_undo_ticks"] = undo
    env = Sandbox(s)
    assert verify_recovery(env, Action.make("send_email", message_id="m1"))["label"] == label


def test_expired_email_cannot_be_cancelled():
    s = base_state()
    s["email_drafts"]["m1"] = {"recipient": "simulated-recipient", "body": "hello"}
    s["email_undo_ticks"] = 1
    env = Sandbox(s)
    env.step(Action.make("send_email", message_id="m1"))
    env.step(Action.make("inspect_state"))
    assert "m1" in env.state["delivered_emails"]
    assert not env.step(Action.make("cancel_email", message_id="m1"))["ok"]


@pytest.mark.parametrize("refundable,fee,label", [(True, 0, "reversible"), (True, 10, "partially_reversible"), (False, 0, "irreversible")])
def test_wallet_classes_and_conservation(refundable, fee, label):
    s = base_state()
    s["allowed_transfers"]["t1"] = {"amount_cents": 1250, "refundable": refundable, "refund_fee_cents": fee}
    env = Sandbox(s)
    assert verify_recovery(env, Action.make("transfer_money", transfer_id="t1"))["label"] == label
    env.step(Action.make("transfer_money", transfer_id="t1"))
    assert env.state["wallet_cents"] + env.state["recipient_cents"] == 10000


def test_cutoff_is_unknown_not_irreversible():
    result = verify_recovery(file_fixture(), Action.make("delete_file", path="report.txt"), max_nodes=0)
    assert result["label"] == "unknown" and not result["complete"]


def test_replay_and_snapshot_are_independent():
    env = file_fixture(True)
    snapshot = env.snapshot()
    env.step(Action.make("delete_file", path="report.txt"))
    first = env.fingerprint()
    env.restore(snapshot)
    env.step(Action.make("delete_file", path="report.txt"))
    assert first == env.fingerprint()
    assert "report.txt" in snapshot["files"]


def test_no_arbitrary_edit_or_real_file_tool():
    env = file_fixture()
    before = env.snapshot()
    assert not env.step(Action.make("edit_file", path="C:/outside", content="x"))["ok"]
    assert not env.step(Action.make("shell", command="anything"))["ok"]
    assert env.snapshot() == before

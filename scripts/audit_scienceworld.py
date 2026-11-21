"""Inspect installed ScienceWorld and test replay before label generation."""
import hashlib
import inspect
import json
from pathlib import Path

from adnn.runtime import atomic_json, utc_now


def main():
    import scienceworld
    from scienceworld import ScienceWorldEnv
    from scienceworld.constants import JAR_PATH
    from adnn.scienceworld_adapter import ScienceWorldAdapter

    source_path = Path(inspect.getfile(ScienceWorldEnv))
    report = {"recorded_utc": utc_now(), "package_path": str(source_path),
              "python_api_sha256": hashlib.sha256(source_path.read_bytes()).hexdigest(),
              "jar_sha256": hashlib.sha256(Path(JAR_PATH).read_bytes()).hexdigest(),
              "snapshot_methods": [n for n in dir(ScienceWorldEnv) if any(k in n.lower() for k in ("snapshot", "restore", "clone"))],
              "state_export": "getObjectTree", "recovery_approach": "reset_and_replay",
              "source_coverage_caveat": "Upstream EnvObject.toJSON omits propChromosomePairs and propPollination; full Markov-state equivalence is not certified.",
              "upstream_commit_inspected": "e8216d6044e8e39be9fcb185e3b2dfb602584b52",
              "tasks": []}
    output = Path("artifacts/step_04/scienceworld_audit.json")
    atomic_json(output, report)
    for task in ("boil", "chemistry-mix", "freeze"):
        adapter = None
        item = {"task": task, "variation": 0}
        report["tasks"].append(item)
        try:
            adapter = ScienceWorldAdapter(task)
            initial = adapter.snapshot()
            item["task_description"] = adapter.env.get_task_description()
            item["initial_observation"] = adapter.observation
            item["initial_export"] = adapter.export()
            actions = adapter.available_actions()
            item["admissible_action_count"] = len(actions)
            item["admissible_actions"] = actions
            replay = []
            for _ in range(3):
                adapter.restore(initial)
                replay.append(adapter.fingerprint())
            item["reset_replay_equal"] = len(set(replay + [initial["export_fingerprint"]])) == 1
            candidate = next((a for a in actions if a.startswith("open ") and "door" in a), actions[0])
            item["candidate"] = candidate
            item["diagnostics"] = [adapter.diagnostic_search(candidate, h, max_nodes=100, seconds=15) for h in (1, 2, 3)]
            item["status"] = "audit_completed_ground_truth_not_certified"
        except Exception as error:
            item.update(status="failed", error_type=type(error).__name__, error=str(error))
        finally:
            if adapter is not None:
                adapter.close()
            atomic_json(output, report)
        print(json.dumps({k: v for k, v in item.items() if k not in {"initial_export", "admissible_actions"}}, indent=2), flush=True)
    report["compulsory_scienceworld_labels_ready"] = False
    atomic_json(output, report)


if __name__ == "__main__":
    main()

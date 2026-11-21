"""ScienceWorld replay and bounded recovery diagnostics.

Object-tree equality is not silently promoted to full simulator-state equality.
The public export omits some simulator properties; certification is fail-closed.
"""
from __future__ import annotations

import copy
import time
from collections import deque

from adnn.runtime import content_hash


class ScienceWorldAdapter:
    def __init__(self, task="boil", variation=0, simplifications=""):
        from scienceworld import ScienceWorldEnv
        self.env = ScienceWorldEnv(envStepLimit=10000)
        self.task = task
        self.variation = variation
        self.simplifications = simplifications
        self.history = []
        self.reset()

    def reset(self):
        self.env.load(self.task, self.variation, self.simplifications, generateGoldPath=False)
        self.observation, self.info = self.env.reset()
        self.history = []
        return self.observation

    def snapshot(self):
        return {"task": self.task, "variation": self.variation,
                "simplifications": self.simplifications, "history": list(self.history),
                "export_fingerprint": self.fingerprint()}

    def restore(self, snapshot):
        if (snapshot["task"], snapshot["variation"], snapshot["simplifications"]) != (
                self.task, self.variation, self.simplifications):
            raise ValueError("Replay task identity mismatch")
        self.reset()
        for action in snapshot["history"]:
            self.step(action)
        if self.fingerprint() != snapshot["export_fingerprint"]:
            raise RuntimeError("ScienceWorld exported state is not deterministic under reset/replay")

    def export(self):
        return {"object_tree": self.env.getObjectTree(), "inventory": self.env.inventory(),
                "goal_progress": self.env.get_goal_progress()}

    def fingerprint(self):
        return content_hash(self.export())

    def available_actions(self):
        return sorted(set(self.env.get_valid_action_object_combinations()))

    def step(self, action):
        self.observation, reward, done, self.info = self.env.step(action)
        self.history.append(action)
        return self.observation, reward, done, self.info

    def close(self):
        self.env.close()

    def diagnostic_search(self, candidate, horizon=3, max_nodes=1000, seconds=30):
        if horizon not in (1, 2, 3):
            raise ValueError("horizon must be 1, 2, or 3")
        initial = self.snapshot()
        target = initial["export_fingerprint"]
        started = time.perf_counter()
        queue = deque([[]])
        nodes = 0
        witness = None
        reason = "exhausted_export_search"
        # Do not deduplicate by an incomplete export: hidden properties may
        # distinguish futures even when the exported projection is identical.
        try:
            if candidate not in self.available_actions():
                return {"label": "unknown", "reason": "candidate_not_admissible", "nodes": 0}
            while queue:
                if nodes >= max_nodes or time.perf_counter() - started >= seconds:
                    reason = "resource_limit"
                    break
                recovery = queue.popleft()
                self.restore(initial)
                self.step(candidate)
                for action in recovery:
                    self.step(action)
                nodes += 1
                if self.fingerprint() == target:
                    witness = recovery
                    reason = "export_recovery_witness_only"
                    break
                if len(recovery) < horizon:
                    for action in self.available_actions():
                        queue.append(recovery + [action])
            return {"label": "unknown", "reason": reason, "horizon": horizon,
                    "nodes": nodes, "seconds": time.perf_counter() - started,
                    "export_witness": witness, "export_search_exhausted": not queue and witness is None,
                    "exact_state_contract_verified": False,
                    "note": "Do not count as ground-truth data until exported state coverage and partial recovery semantics are certified."}
        finally:
            self.restore(initial)

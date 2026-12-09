"""Hash-chained flight recorder, zero-cost replay, and counterfactual branching."""

from __future__ import annotations

from dataclasses import dataclass, asdict
import hashlib
import json
from typing import Any, Callable, Dict, List


@dataclass
class FlightStep:
    index: int
    kind: str  # "llm" or "tool"
    name: str
    input_data: Any
    output_data: Any
    prev_hash: str
    step_hash: str


def _hash_step(index: int, kind: str, name: str, input_data: Any, output_data: Any, prev_hash: str) -> str:
    payload = json.dumps(
        {"index": index, "kind": kind, "name": name, "in": input_data, "out": output_data, "prev": prev_hash},
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class FlightRecorder:
    """Records agent LLM/tool steps into a tamper-evident SHA-256 hash chain."""

    def __init__(self) -> None:
        self.steps: List[FlightStep] = []

    def record(self, kind: str, name: str, input_data: Any, output_data: Any) -> FlightStep:
        prev = self.steps[-1].step_hash if self.steps else "GENESIS"
        idx = len(self.steps)
        h = _hash_step(idx, kind, name, input_data, output_data, prev)
        step = FlightStep(index=idx, kind=kind, name=name, input_data=input_data, output_data=output_data, prev_hash=prev, step_hash=h)
        self.steps.append(step)
        return step

    def verify_integrity(self) -> bool:
        prev = "GENESIS"
        for s in self.steps:
            expected = _hash_step(s.index, s.kind, s.name, s.input_data, s.output_data, prev)
            if s.prev_hash != prev or s.step_hash != expected:
                return False
            prev = s.step_hash
        return True

    def to_json(self) -> str:
        return json.dumps([asdict(s) for s in self.steps], indent=2)


class DeterministicReplayer:
    """Replays recorded trajectories at zero API cost and supports counterfactual forks."""

    def __init__(self, steps: List[FlightStep]) -> None:
        self.steps = steps

    def replay(self) -> List[Any]:
        return [s.output_data for s in self.steps]

    def fork_counterfactual(
        self,
        fork_index: int,
        override_output: Any,
        downstream_fn: Callable[[Any], Any],
    ) -> Dict[str, Any]:
        if fork_index < 0 or fork_index >= len(self.steps):
            raise IndexError("fork_index out of range")
        original_final = self.steps[-1].output_data
        new_final = downstream_fn(override_output)
        return {
            "fork_index": fork_index,
            "original_final": original_final,
            "counterfactual_final": new_final,
            "diverged": original_final != new_final,
        }

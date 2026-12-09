"""Runnable CLI demo for FlightRecorder and DeterministicReplayer."""

from __future__ import annotations

from .recorder import DeterministicReplayer, FlightRecorder


def main() -> None:
    rec = FlightRecorder()
    rec.record("tool", "search_jobs", {"q": "AI Engineer"}, ["Job A", "Job B"])
    rec.record("llm", "rank_jobs", {"jobs": ["Job A", "Job B"]}, "Top pick: Job A")
    print("Integrity valid:", rec.verify_integrity())

    replayer = DeterministicReplayer(rec.steps)
    print("Zero-cost replay:", replayer.replay())
    diff = replayer.fork_counterfactual(0, ["Job C"], lambda jobs: f"Top pick: {jobs[0]}")
    print("Counterfactual diff:", diff)


if __name__ == "__main__":
    main()

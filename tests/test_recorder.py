import unittest
from flight_recorder import DeterministicReplayer, FlightRecorder


class TestFlightRecorder(unittest.TestCase):
    def test_integrity_replay_and_counterfactual(self):
        rec = FlightRecorder()
        rec.record("tool", "db", {"id": 1}, {"plan": "free"})
        rec.record("llm", "decide", {"plan": "free"}, "reject")
        self.assertTrue(rec.verify_integrity())

        rep = DeterministicReplayer(rec.steps)
        self.assertEqual(rep.replay(), [{"plan": "free"}, "reject"])

        diff = rep.fork_counterfactual(0, {"plan": "pro"}, lambda x: "approve" if x["plan"] == "pro" else "reject")
        self.assertTrue(diff["diverged"])
        self.assertEqual(diff["counterfactual_final"], "approve")


if __name__ == "__main__":
    unittest.main()

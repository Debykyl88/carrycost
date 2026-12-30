import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import agent_monitor as am
import demo


class CostTest(unittest.TestCase):
    def parts(self, **kw):
        return {**am.empty_parts(), **kw}

    def test_input_and_output(self):
        got = am.cost("claude-sonnet-5-6", self.parts(input=1_000_000, output=1_000_000))
        self.assertAlmostEqual(got, 12.0)

    def test_long_prompt_factor(self):
        got = am.cost("claude-haiku-5-5", self.parts(input=200_000))
        self.assertAlmostEqual(got, 0.1)

    def test_unknown_model(self):
        self.assertIsNone(am.cost("some-other-model", self.parts(input=10)))


class TextTest(unittest.TestCase):
    def test_model_name(self):
        self.assertEqual(am.model_name("claude-opus-5-6[1m]"), "Opus 5.6")

    def test_system_reminders_are_dropped(self):
        self.assertEqual(am.prompt_text("<system-reminder>x</system-reminder>hello"), "hello")


class LedgerTest(unittest.TestCase):
    def test_demo_session(self):
        root = Path(demo.write_demo())
        ledger = am.build_session(root / "projects" / "-home-dev-acme-shop", demo.SID)["ledger"]
        flagged = [(i["who"], i["detail"], f) for i in ledger["items"] for f in i["flags"] if f != "large"]
        self.assertIn(("main", "src/checkout/cart.py", "read again"), flagged)
        self.assertNotIn(("main", "src/checkout/pricing.py", "read again"), flagged)  # only a subagent read it before
        self.assertIn(("main", "pytest -q", "same error again"), flagged)
        self.assertGreater(ledger["total"], ledger["flagged"])

    def test_first_request_writes_then_reads(self):
        item = {"tokens": 1_000_000, "requests": 0, "cost": 0.0}
        am.carry([item], "claude-sonnet-5-6")
        am.carry([item], "claude-sonnet-5-6")
        self.assertAlmostEqual(item["cost"], 2.5 + 0.1)


if __name__ == "__main__":
    unittest.main()

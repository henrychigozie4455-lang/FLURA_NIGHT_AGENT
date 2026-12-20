import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from flura_night_agent.report import morning_report
from flura_night_agent.runner import NightShift
from flura_night_agent import agents

FAKE_MARKET = {"tokens": [{"symbol": "SOL", "price_usd": 60.0, "change_1h_pct": 1.0,
    "change_24h_pct": 5.0, "liquidity_usd": 10_000_000, "market_cap_usd": 30_000_000_000}],
    "top_gainer": "SOL"}

class TestReport(unittest.TestCase):
    def test_empty_report(self):
        self.assertIn("No cycles", morning_report([]))
    def test_report_sections(self):
        cycle = {"cycle": 1, "ts": "2026-12-20T00:00:00+00:00", "market": FAKE_MARKET,
                 "risk": {"verdict": "OK", "health": [{"url": "x", "ok": True, "status": 200, "ms": 10}], "flags": []},
                 "scout": {"new_since_last_cycle": [], "launches": []}}
        md = morning_report([cycle])
        for s in ["Morning Report", "Market Watcher", "Risk Sentinel", "Launch Scout", "SOL"]:
            self.assertIn(s, md)

class TestCheckpointResume(unittest.TestCase):
    def test_resume_without_repeating_cycles(self):
        with tempfile.TemporaryDirectory() as d:
            s = NightShift(d)
            s.state["cycles_done"] = 2
            s.state["cycles"] = [{"cycle": 1}, {"cycle": 2}]
            s._save()
            again = NightShift(d)  # simulate crash + restart
            self.assertEqual(again.state["cycles_done"], 2)
            self.assertEqual(len(again.state["cycles"]), 2)
    def test_atomic_state_file(self):
        with tempfile.TemporaryDirectory() as d:
            s = NightShift(d); s._save()
            self.assertTrue((Path(d) / "state.json").exists())
            json.loads((Path(d) / "state.json").read_text())

class TestRiskFlags(unittest.TestCase):
    def test_thin_liquidity_flagged(self):
        market = {"tokens": [{"symbol": "XYZ", "liquidity_usd": 100, "change_1h_pct": 0}]}
        orig = agents.fetch_status
        agents.fetch_status = lambda url: {"url": url, "ok": True, "status": 200, "ms": 5}
        orig_json = agents.fetch_json
        agents.fetch_json = lambda url: {"paystack_public_key": "pk_test_x"}
        try:
            out = agents.RiskSentinel().run(market)
        finally:
            agents.fetch_status, agents.fetch_json = orig, orig_json
        self.assertEqual(out["verdict"], "ATTENTION")
        self.assertTrue(any("XYZ" in f["msg"] for f in out["flags"]))

if __name__ == "__main__":
    unittest.main()

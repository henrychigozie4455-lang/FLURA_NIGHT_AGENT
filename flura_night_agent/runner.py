"""Unattended runner with checkpoint/resume (the pull-the-plug test)."""
import json, os, time
from datetime import datetime, timezone
from pathlib import Path
from .agents import MarketWatcher, RiskSentinel, LaunchScout
from .report import morning_report

def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

class NightShift:
    def __init__(self, state_dir="logs"):
        self.dir = Path(state_dir); self.dir.mkdir(parents=True, exist_ok=True)
        self.state_file = self.dir / "state.json"
        self.log_file = self.dir / "night-shift.jsonl"
        self.state = self._load()
    def _load(self):
        if self.state_file.exists():
            try:
                return json.loads(self.state_file.read_text())
            except Exception:
                pass
        return {"run_id": None, "started_at": None, "cycles_done": 0,
                "seen_launches": [], "cycles": []}
    def _save(self):
        tmp = self.state_file.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.state))
        os.replace(tmp, self.state_file)  # atomic: crash-safe checkpoint
    def _log(self, event):
        event = {"ts": _now(), **event}
        with self.log_file.open("a") as f:
            f.write(json.dumps(event) + "\n")
        print(json.dumps(event), flush=True)
    def cycle(self):
        n = self.state["cycles_done"] + 1
        self._log({"event": "cycle_start", "cycle": n})
        market = MarketWatcher().run()
        risk = RiskSentinel().run(market)
        scout = LaunchScout().run(set(self.state["seen_launches"]))
        record = {"cycle": n, "ts": _now(), "market": market, "risk": risk,
                  "scout": {"new_since_last_cycle": scout["new_since_last_cycle"],
                            "launches": scout["launches"]}}
        self.state["seen_launches"] = sorted(set(self.state["seen_launches"]) | set(scout["seen_addresses"]))
        self.state["cycles"].append(record)
        self.state["cycles_done"] = n
        self._save()  # checkpoint AFTER the cycle: resume never repeats it
        self._log({"event": "cycle_done", "cycle": n, "verdict": risk["verdict"],
                   "top_gainer": market.get("top_gainer"),
                   "new_launches": len(scout["new_since_last_cycle"])})
        return record
    def run(self, hours=6.0, interval=900):
        total = max(1, int(hours * 3600 // interval)) if interval else 1
        if not self.state["run_id"]:
            self.state["run_id"] = f"night-{int(time.time())}"
            self.state["started_at"] = _now(); self._save()
        resumed = self.state["cycles_done"]
        self._log({"event": "shift_start", "run_id": self.state["run_id"],
                   "planned_cycles": total, "resuming_from_cycle": resumed})
        while self.state["cycles_done"] < total:
            try:
                self.cycle()
            except Exception as e:  # noqa: BLE001 - survive the night
                self._log({"event": "cycle_error", "error": str(e)})
                self.state["cycles_done"] += 1; self._save()
            if self.state["cycles_done"] < total:
                time.sleep(interval)
        report = self.write_report()
        self._log({"event": "shift_done", "cycles": self.state["cycles_done"], "report": str(report)})
        return report
    def write_report(self, path=None):
        path = Path(path) if path else Path("reports") / "morning-report.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(morning_report(self.state["cycles"], self.state.get("started_at")))
        return path

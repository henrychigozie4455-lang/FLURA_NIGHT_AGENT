import argparse, json
from .runner import NightShift
from .omega_adapter import omega_status

def main():
    p = argparse.ArgumentParser(prog="flura-night-agent",
        description="Flura Night Agent: agents that watch Flura while you sleep.")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run the night shift unattended")
    r.add_argument("--hours", type=float, default=6.0)
    r.add_argument("--interval", type=int, default=900, help="seconds between cycles")
    r.add_argument("--state-dir", default="logs")
    sub.add_parser("once", help="run a single cycle now")
    sub.add_parser("report", help="regenerate the morning report from checkpoints")
    sub.add_parser("status", help="show checkpoint + Omega status")
    a = p.parse_args()
    shift = NightShift(getattr(a, "state_dir", "logs"))
    if a.cmd == "run":
        print("Morning report:", shift.run(hours=a.hours, interval=a.interval))
    elif a.cmd == "once":
        rec = shift.cycle(); print("Report:", shift.write_report())
        print(json.dumps({"cycle": rec["cycle"], "verdict": rec["risk"]["verdict"]}))
    elif a.cmd == "report":
        print("Report:", shift.write_report())
    elif a.cmd == "status":
        print(json.dumps({"run_id": shift.state["run_id"],
                          "cycles_done": shift.state["cycles_done"],
                          "started_at": shift.state["started_at"],
                          "omega": omega_status()}, indent=2))

if __name__ == "__main__":
    main()

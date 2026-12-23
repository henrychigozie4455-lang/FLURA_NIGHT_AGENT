# 🌙 Flura Night Agent

**A team of AI agents that watches [Flura](https://buildivia.vercel.app) while you sleep — and leaves a morning report.**

Built for the **WeMakeDevs Night Shift hackathon** (Dec 17–23, 2026): build with
[Tirion](https://www.wemakedevs.org/hackathons/nightshift) (Sonar's coding agent),
run on [Omega](https://github.com/future-agi/omega) (Future AGI's agent framework).

Flura is a Solana meme-coin app (buy from your bank account, swap, P2P, launchpad).
Its founder used to wake up and manually check: *Is the site up? Is the payments
config alive? What did SOL/BONK do overnight? Any new launches worth listing?
Anything risky?* That's the boring developer chore this crew now does unattended.

## The crew

| Agent | Night job |
|---|---|
| 📈 **Market Watcher** | Live SOL/BONK/WIF/POPCAT/USDT prices, 1h/24h moves, liquidity, market cap (DexScreener, no API key) |
| 🛡️ **Risk Sentinel** | Thin-liquidity + wild-move flags; health-checks `buildivia.vercel.app` and `/api/config` |
| 🚀 **Launch Scout** | New Solana token launches, deduped against memory across cycles |
| ☀️ **Morning Reporter** | Turns the night's checkpoints into `reports/morning-report.md` |

## Quickstart (zero API keys)

```bash
git clone <your-public-repo-url> flura-night-agent
cd flura-night-agent
python -m flura_night_agent once            # one real cycle, right now
python -m flura_night_agent run --hours 6 --interval 900   # the night shift
python -m flura_night_agent status
python -m unittest discover -s tests -v
```

Python 3.10+, standard library only. Every cycle appends structured JSONL to
`logs/night-shift.jsonl` and atomically checkpoints `logs/state.json`.

## Pull-the-plug test 🔌

Kill the process mid-shift (`Ctrl-C`, `kill`, laptop lid — your choice), then run
the same command again. The runner resumes from the checkpoint: completed cycles
are **never repeated**, seen launches stay seen, and the morning report covers the
whole night. Checkpoint writes are atomic (write-temp-then-rename), so a crash
mid-save can't corrupt state.

## Architecture

```
flura_night_agent/
  agents.py        MarketWatcher · RiskSentinel · LaunchScout
  runner.py        unattended loop, JSONL log, atomic checkpoint/resume
  report.py        Morning Reporter (markdown)
  omega_adapter.py optional Omega bridge (standalone by default)
  __main__.py      CLI: run / once / report / status
omega/team.ts      Omega team definition (supervisor + schedule + memory)
tests/             unittest suite (report, resume, risk flags)
```

## Running on Omega (Future AGI)

Omega agents are TypeScript (Node ≥ 22.18); Python talks to a served agent via
`omega-client`. The deterministic data work stays in Python (zero keys, testable);
Omega supervises: schedule, memory across nights, report review.

```bash
npm i -g @future-agi/omega
omega --version
omega serve                      # serve the team in omega/team.ts
pip install omega-client         # Python bridge
OMEGA_URL=http://localhost:<port> python -m flura_night_agent run --hours 6
```

Docs: https://docs.futureagi.com/docs/omega/ · Repo: https://github.com/future-agi/omega

## Building with Tirion + SonarQube (honest note)

This scaffold was prepared ahead of opening Tirion; the hackathon requires the
project be built with Tirion, so do this before submitting — and say so in the demo:

```bash
curl -fsSL https://raw.githubusercontent.com/tirioncode/tirion/main/install.sh | sh
cd flura-night-agent && tirion   # pick a provider, ask Tirion to extend/review the crew
```

1. Push to a **public** GitHub repo (MIT license included, no secrets — verify with `git grep -i key`).
2. Import the repo into **SonarQube Cloud** (free for public projects); `sonar-project.properties` is included.
3. Connect Tirion to SonarQube via **TDM**, sign in, select the project.
4. Have Tirion make a change on a branch; check what SonarQube reports; fix issues with Tirion.
5. `main` must pass the event quality gate — do not weaken the gate. Link the SonarQube project in your submission.

## Demo video script (≤ 3 minutes)

1. **0:00** The chore: "I used to check Flura by hand every morning."
2. **0:20** Tirion: open the project, ask for a small change, show SonarQube gate green on `main`.
3. **0:50** Start the shift: `python -m flura_night_agent run --hours 6 --interval 900` (+ Omega serving the team).
4. **1:20** Show a live cycle: market table, health checks, new launches in the JSONL log.
5. **1:50** **Pull the plug**: kill the process, restart, show it resume without repeating cycles.
6. **2:20** Morning report walkthrough. End on the report headline.

## Submission checklist

- [ ] Registered on WeMakeDevs Night Shift (solo or team ≤ 4)
- [ ] Public repo + MIT license + this README, no secrets
- [ ] Built/extended with Tirion; SonarQube project linked, gate passing on `main`
- [ ] Agents run on Omega (`omega serve` + `OMEGA_URL`)
- [ ] 6+ hour unattended run log (`logs/night-shift.jsonl`)
- [ ] Demo video ≤ 3 min showing Tirion, agents running, pull-the-plug test
- [ ] Star Omega on GitHub (HomeView draw); X/LinkedIn post tagging @SonarSource @FutureAGI_ @WeMakeDevs
- [ ] Feedback form submitted before **Dec 23, 11:59 PM IST**

_Not financial advice. Flura is a Testnet project._

SonarQube Cloud: organization henrychigozie4455-lang, project FLURA_NIGHT_AGENT (public, main).

/**
 * Flura Night Agent — Omega team definition (Future AGI Omega).
 *
 * Install:  npm i -g @future-agi/omega   (Node >= 22.18)
 *           npm install @future-agi/omega-core @future-agi/omega-sdk
 * Serve:    omega serve                  (then set OMEGA_URL for the Python crew)
 * Docs:     https://docs.futureagi.com/docs/omega/
 *
 * The Python crew (flura_night_agent/) does the deterministic data work
 * (DexScreener, health checks) with zero API keys; this Omega team is
 * the long-running supervisor: it schedules the crew every 15 minutes,
 * keeps memory across nights, and reviews the morning report.
 */
export const fluraNightTeam = {
  name: "flura-night-agent",
  goal: "Watch Flura (buildivia.vercel.app) overnight and deliver a morning report.",
  schedule: "*/15 * * * *", // every 15 minutes, 6+ hours unattended
  agents: [
    { name: "market-watcher", role: "Track SOL/BONK/WIF/POPCAT/USDT prices, gainers, liquidity via DexScreener." },
    { name: "risk-sentinel", role: "Flag thin liquidity, wild 1h moves, site/API health failures." },
    { name: "launch-scout", role: "Spot new Solana token launches, dedupe against memory." },
    { name: "morning-reporter", role: "Turn the night's checkpoints into a clear morning report." },
  ],
  tools: [
    { name: "run_night_cycle", command: "python -m flura_night_agent once" },
    { name: "morning_report", command: "python -m flura_night_agent report" },
  ],
  checkpoint: { file: "logs/state.json", resume: true }, // pull-the-plug safe
};
export default fluraNightTeam;

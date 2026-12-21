from datetime import datetime, timezone

def _money(v):
    if v is None: return "—"
    if abs(v) >= 1e9: return f"${v/1e9:.2f}B"
    if abs(v) >= 1e6: return f"${v/1e6:.2f}M"
    if abs(v) >= 1e3: return f"${v/1e3:.1f}K"
    return f"${v:,.4f}" if abs(v) < 1 else f"${v:,.2f}"

def morning_report(cycles, started_at=None):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [f"# 🌙 Flura Night Agent — Morning Report", "",
             f"_Generated {now} · {len(cycles)} cycle(s) completed while you slept._", ""]
    if not cycles:
        return "\n".join(lines + ["No cycles completed yet. Start: `python -m flura_night_agent run --hours 6`", ""])
    first, last = cycles[0], cycles[-1]
    lines += [f"**Shift:** {first['ts']} → {last['ts']}  ",
              f"**Site verdict:** {last['risk']['verdict']}  ",
              f"**Top gainer (24h):** {last['market'].get('top_gainer') or '—'}", "",
              "## 📈 Market Watcher", "",
              "| Token | Price | 1h | 24h | Liquidity | Market cap |",
              "|---|---|---|---|---|---|"]
    for t in last["market"]["tokens"]:
        if t.get("error"):
            lines.append(f"| {t['symbol']} | — | — | — | — | {t['error']} |"); continue
        lines.append(f"| {t['symbol']} | {_money(t['price_usd'])} | {t['change_1h_pct']:+.2f}% | "
                     f"{t['change_24h_pct']:+.2f}% | {_money(t['liquidity_usd'])} | {_money(t['market_cap_usd'])} |"
                     if t.get("change_24h_pct") is not None and t.get("change_1h_pct") is not None else f"| {t['symbol']} | {_money(t['price_usd'])} | — | — | — | — |")
    # price drift across the night
    lines += ["", "### Overnight drift (first → last cycle)", ""]
    fmap = {t["symbol"]: t for t in first["market"]["tokens"]}
    for t in last["market"]["tokens"]:
        f = fmap.get(t["symbol"], {})
        if f.get("price_usd") and t.get("price_usd"):
            drift = (t["price_usd"] / f["price_usd"] - 1) * 100
            lines.append(f"- **{t['symbol']}**: {_money(f['price_usd'])} → {_money(t['price_usd'])} ({drift:+.2f}%)")
    lines += ["", "## 🛡️ Risk Sentinel", ""]
    for h in last["risk"]["health"]:
        lines.append(f"- {'✅' if h['ok'] else '🔴'} `{h['url']}` — {h.get('status','')} {h.get('ms','')}ms")
    all_flags = [f for c in cycles for f in c["risk"]["flags"]]
    if all_flags:
        lines += ["", f"**{len(all_flags)} flag(s) overnight:**", ""]
        lines += [f"- {'🔴' if f['level']=='high' else '🟡'} {f['msg']}" for f in all_flags[-20:]]
    else:
        lines += ["", "No risk flags overnight. Quiet night. 😴"]
    total_new = sum(len(c["scout"]["new_since_last_cycle"]) for c in cycles)
    lines += ["", "## 🚀 Launch Scout", "",
              f"**{total_new} new Solana launch(es)** spotted during the shift.", ""]
    for c in cycles:
        for l in c["scout"]["new_since_last_cycle"][:5]:
            lines.append(f"- `{l['address']}` {l['description']}")
    lines += ["", "---", "_Flura Night Agent · Market Watcher · Risk Sentinel · Launch Scout · Morning Reporter_",
              "_Not financial advice. Testnet project: buildivia.vercel.app_", ""]
    return "\n".join(lines)

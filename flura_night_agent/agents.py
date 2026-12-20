"""The night crew: four small agents, one boring job done well."""
from .http_util import fetch_json, fetch_status

WATCH_TOKENS = {  # symbol -> Solana mint (public addresses)
    "SOL": "So11111111111111111111111111111111111111112",
    "BONK": "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263",
    "WIF": "EKpQGSJtjMFqKZ9KQanSqYXRcF8fBopzLHYxdM65zcjm",
    "POPCAT": "7GCihgDB8fe6KNjn2MYtkzZcRjQy3t9GHdC8uHYmW2hr",
    "USDT": "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB",
}
SITE = "https://buildivia.vercel.app"

def _best_pair(pairs):
    sol = [p for p in (pairs or []) if p.get("chainId") == "solana"]
    if not sol:
        return None
    return max(sol, key=lambda p: (p.get("liquidity") or {}).get("usd") or 0)

class MarketWatcher:
    name = "market-watcher"
    def run(self):
        mints = ",".join(WATCH_TOKENS.values())
        data = fetch_json(f"https://api.dexscreener.com/latest/dex/tokens/{mints}")
        by_mint = {}
        for pair in data.get("pairs") or []:
            mint = (pair.get("baseToken") or {}).get("address")
            cur = by_mint.get(mint)
            if cur is None or ((pair.get("liquidity") or {}).get("usd") or 0) > ((cur.get("liquidity") or {}).get("usd") or 0):
                by_mint[mint] = pair
        rows = []
        for symbol, mint in WATCH_TOKENS.items():
            p = by_mint.get(mint)
            if not p or ((p.get("liquidity") or {}).get("usd") or 0) < 50_000:
                try:  # multi-token endpoint truncates pairs; refetch singly
                    single = fetch_json(f"https://api.dexscreener.com/latest/dex/tokens/{mint}")
                    better = _best_pair(single.get("pairs"))
                    if better and ((better.get("liquidity") or {}).get("usd") or 0) > ((p or {}).get("liquidity") or {}).get("usd", 0):
                        p = better
                except Exception:
                    pass
            if not p:
                rows.append({"symbol": symbol, "error": "no pair found"})
                continue
            rows.append({
                "symbol": symbol,
                "price_usd": float(p.get("priceUsd") or 0),
                "change_24h_pct": (p.get("priceChange") or {}).get("h24"),
                "change_1h_pct": (p.get("priceChange") or {}).get("h1"),
                "liquidity_usd": (p.get("liquidity") or {}).get("usd"),
                "market_cap_usd": p.get("marketCap") or p.get("fdv"),
                "volume_24h_usd": (p.get("volume") or {}).get("h24"),
            })
        gainers = sorted([r for r in rows if r.get("change_24h_pct") is not None],
                         key=lambda r: r["change_24h_pct"], reverse=True)
        return {"tokens": rows, "top_gainer": gainers[0]["symbol"] if gainers else None}

class RiskSentinel:
    name = "risk-sentinel"
    def run(self, market):
        flags = []
        for t in market.get("tokens", []):
            liq = t.get("liquidity_usd") or 0
            if t.get("error"):
                flags.append({"level": "warn", "msg": f"{t['symbol']}: {t['error']}"})
            elif liq < 50_000:
                flags.append({"level": "high", "msg": f"{t['symbol']} liquidity thin: ${liq:,.0f}"})
            ch = t.get("change_1h_pct")
            if ch is not None and abs(ch) >= 15:
                flags.append({"level": "warn", "msg": f"{t['symbol']} moved {ch:+.1f}% in 1h"})
        health = [fetch_status(SITE + "/"), fetch_status(SITE + "/api/config")]
        for h in health:
            if not h["ok"]:
                flags.append({"level": "high", "msg": f"{h['url']} unhealthy: {h.get('status')} {h.get('error','')}"})
            elif h["ms"] > 4000:
                flags.append({"level": "warn", "msg": f"{h['url']} slow: {h['ms']}ms"})
        # config shape check without leaking values
        try:
            cfg = fetch_json(SITE + "/api/config")
            health.append({"url": SITE + "/api/config#shape", "ok": "paystack_public_key" in cfg,
                           "keys": sorted(cfg.keys())})
            if "paystack_public_key" not in cfg:
                flags.append({"level": "high", "msg": "Paystack public key missing from /api/config"})
        except Exception as e:  # noqa: BLE001
            flags.append({"level": "high", "msg": f"config check failed: {e}"})
        return {"health": health, "flags": flags,
                "verdict": "ATTENTION" if any(f["level"] == "high" for f in flags) else "OK"}

class LaunchScout:
    name = "launch-scout"
    def run(self, seen):
        data = fetch_json("https://api.dexscreener.com/token-profiles/latest/v1")
        launches, new = [], []
        for item in (data or [])[:60]:
            if item.get("chainId") != "solana":
                continue
            addr = item.get("tokenAddress")
            entry = {"address": addr, "url": item.get("url"),
                     "description": (item.get("description") or "")[:140]}
            launches.append(entry)
            if addr and addr not in seen:
                new.append(entry)
        return {"launches": launches[:12], "new_since_last_cycle": new[:12],
                "seen_addresses": [l["address"] for l in launches if l["address"]]}

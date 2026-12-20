import json, time, urllib.request, urllib.error
UA = {"User-Agent": "flura-night-agent/1.0 (+https://buildivia.vercel.app)"}
def fetch_json(url, timeout=20, retries=2):
    last = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8", "replace"))
        except Exception as e:  # noqa: BLE001 - agent must survive bad nights
            last = e
            time.sleep(1.5 * (attempt + 1))
    raise last
def fetch_status(url, timeout=20):
    started = time.time()
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(200_000).decode("utf-8", "replace")
            return {"url": url, "status": r.status, "ok": 200 <= r.status < 400,
                    "ms": round((time.time() - started) * 1000), "bytes": len(body),
                    "title_ok": "Flura" in body}
    except urllib.error.HTTPError as e:
        return {"url": url, "status": e.code, "ok": False,
                "ms": round((time.time() - started) * 1000), "error": str(e)}
    except Exception as e:  # noqa: BLE001
        return {"url": url, "status": None, "ok": False,
                "ms": round((time.time() - started) * 1000), "error": str(e)}

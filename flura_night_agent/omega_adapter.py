"""Omega (Future AGI) adapter.

Omega agents are defined in TypeScript and served with `omega serve`;
Python talks to a served agent via the zero-dependency `omega-client`
(pip install omega-client). This adapter is optional: the night crew
runs standalone with zero keys, and when OMEGA_URL points at a served
Omega agent, each cycle summary is also handed to Omega for its
memory/evaluation layer. See omega/team.ts for the Omega-side team.
"""
import os

def omega_status():
    try:
        import omega_client  # noqa: F401
        installed = True
    except Exception:
        installed = False
    return {"omega_client_installed": installed,
            "omega_url": os.environ.get("OMEGA_URL"),
            "mode": "served-agent" if os.environ.get("OMEGA_URL") else "standalone"}

def notify_omega(summary: dict):
    """Best-effort: never let Omega take the night shift down."""
    url = os.environ.get("OMEGA_URL")
    if not url:
        return {"sent": False, "reason": "OMEGA_URL not set (standalone mode)"}
    try:
        import omega_client
        client = omega_client.get_client(base_url=url) if hasattr(omega_client, "get_client") else None
        return {"sent": False, "reason": f"client ready={client is not None}; wire run creation per docs.futureagi.com/docs/omega"}
    except Exception as e:  # noqa: BLE001
        return {"sent": False, "reason": str(e)}

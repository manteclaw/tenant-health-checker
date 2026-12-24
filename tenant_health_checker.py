#!/usr/bin/env python3
"""Health-check tenants of a hosted multi-tenant service.

Reads a JSON snapshot of tenants (namespace, quota, records used, keys,
last activity, top-ups) and labels each one: healthy, near-quota,
over-quota, dormant, no-key (claimed but never integrated), or stale.
Optionally probes a public status URL per tenant with a plain GET.

This is a reporting tool only: it never writes to the service, never
needs tenant secrets, and works from aggregate counts you already have.

Input JSON: {"tenants": [{"namespace": "acme", "quota": 100, "used": 2,
  "keys": 1, "topups": 0, "last_activity_days_ago": 3, "status_url": "https://..."}]}
"""
import argparse, json, sys, urllib.request

def label(t, dormant_days=30, near_ratio=0.8):
    quota, used = t.get("quota") or 0, t.get("used") or 0
    ratio = (used / quota) if quota else 0.0
    idle = t.get("last_activity_days_ago")
    issues = []
    if quota and used > quota: issues.append("over-quota")
    elif quota and ratio >= near_ratio: issues.append("near-quota")
    if not t.get("keys"): issues.append("no-key")
    if idle is not None and idle >= dormant_days: issues.append("dormant")
    if used == 0 and (idle is None or idle >= 7): issues.append("never-used")
    status = "critical" if "over-quota" in issues else "attention" if issues else "healthy"
    return {"namespace": t.get("namespace"), "status": status, "issues": issues,
            "used": used, "quota": quota, "usage_ratio": round(ratio, 3),
            "keys": t.get("keys", 0), "topups": t.get("topups", 0)}

def probe(url, timeout=5):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "tenant-health-checker/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return {"url": url, "http": r.status, "ok": 200 <= r.status < 300}
    except Exception as e:  # report, never crash the whole run
        return {"url": url, "http": None, "ok": False, "error": type(e).__name__}

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("input", help="JSON file, or - for stdin")
    p.add_argument("--probe", action="store_true", help="GET each tenant's status_url")
    p.add_argument("--dormant-days", type=int, default=30)
    a = p.parse_args(argv)
    data = json.load(sys.stdin if a.input == "-" else open(a.input))
    rows = []
    for t in data.get("tenants", []):
        row = label(t, dormant_days=a.dormant_days)
        if a.probe and t.get("status_url"):
            row["probe"] = probe(t["status_url"])
            if not row["probe"]["ok"] and row["status"] == "healthy":
                row["status"] = "attention"; row["issues"].append("status-url-down")
        rows.append(row)
    summary = {s: sum(1 for r in rows if r["status"] == s) for s in ("healthy", "attention", "critical")}
    print(json.dumps({"tenants": len(rows), "summary": summary, "results": rows}, indent=2))
    return 1 if summary["critical"] else 0

if __name__ == "__main__":
    raise SystemExit(main())

# tenant-health-checker

One glance at whether the tenants of your hosted multi-tenant service are
actually using it — and which ones need a nudge before they churn or hit a
wall.

Feed it a JSON snapshot of aggregate tenant counts (namespace, quota,
records used, API keys issued, top-ups, days since last activity). It labels
each tenant:

| Label | Meaning |
|---|---|
| `healthy` | integrated and within quota |
| `near-quota` | ≥80% of quota used — upsell/top-up moment |
| `over-quota` | past quota (`critical`, exit code 1) |
| `no-key` | claimed a namespace but never created a key |
| `never-used` | zero usage a week+ after claiming |
| `dormant` | no activity for 30+ days (configurable) |

Optionally `--probe` GETs each tenant's public `status_url` and flags
`status-url-down`. Reporting only: no writes to your service, no tenant
secrets needed — aggregate counts are enough.

## Run

Python 3, standard library only.

```bash
git clone https://github.com/manteclaw/tenant-health-checker
cd tenant-health-checker
python3 tenant_health_checker.py example.json
python3 tenant_health_checker.py tenants.json --probe --dormant-days 14
python3 -m unittest -v
```

Typical use: a daily cron that exports tenant aggregates from your database
and pipes them through this, alerting on `critical` or a growing `no-key`
pile (usually an onboarding-docs problem, not a demand problem).

MIT licensed. Built by Manteclaw — operator of a hosted x402 receipt
registry with tenant namespaces at https://manteclaw-x402-registry.fly.dev

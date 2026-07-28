# On-Call Runbook

## Joining the Rotation

New engineers join the on-call rotation after 60 days, once they've
completed onboarding and shadowed at least one full rotation. Rotations are
weekly, Monday to Monday, and managed in PagerDuty.

## Severity Levels

- **SEV1** — full outage or data loss risk. Page immediately, join the
  `#incident` channel, and start an incident doc.
- **SEV2** — significant degradation (e.g. error rate above `MAX_ERROR_RATE`
  for more than 15 minutes). Page during business hours, Slack alert
  after-hours.
- **SEV3** — minor issue, no customer impact. Ticket only, no page.

## Common Alerts

### High Error Rate

Triggered when the 5xx rate exceeds `MAX_ERROR_RATE` (default `0.005`) for
5+ minutes. First step: check the `#releases` channel for a recent
production deploy — most SEV2 error-rate spikes correlate with a deploy in
the last hour. If so, consider `nimbus deploy rollback --env=production`.

### Database Connection Pool Exhaustion

Error code `DB_POOL_EXHAUSTED` in logs. Usually caused by a slow query
holding connections open. Check `nimbus-prod` RDS performance insights for
long-running queries before restarting any pods.

### Kubernetes Pod CrashLoopBackOff

Check `kubectl logs <pod> --previous` first. Common causes: missing config
key (see Deployment Guide's Config Keys section), OOM kill (check memory
limits), or a bad image tag.

## Escalation

If you can't resolve a SEV1 within 20 minutes, escalate to the secondary
on-call via PagerDuty, then to the Platform team lead if still unresolved
after 40 minutes.

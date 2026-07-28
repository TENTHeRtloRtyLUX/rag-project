# Monitoring and Alerting

## Alert Thresholds

The primary production alert fires when error rate exceeds MAX_ERROR_RATE
(defined in deployment.md) for more than 2 consecutive minutes. This
triggers the same canary auto-rollback described in the deployment guide.

## Escalation Path

1. Alert fires -> pages the primary on-call engineer (see oncall_runbook.md
   for rotation details).
2. If unacknowledged after 5 minutes, pages the secondary on-call.
3. If the incident is classified SEV1 or SEV2 (see incident_severity_levels.md),
   the engineering manager is automatically looped in.

## Dashboards

The main production dashboard tracks: error rate, p99 latency, deploy
frequency, and active incident count. Link is posted in the #nimbus-oncall
Slack channel.

## Alert Fatigue

Alerts that fire more than 3 times in a week without leading to an
incident should be tuned or removed. Engineers are encouraged to flag
noisy alerts during their on-call rotation.

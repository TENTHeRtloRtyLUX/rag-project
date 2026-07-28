# Incident Severity Levels

## SEV1 - Critical

Full outage or data loss affecting all customers. Page immediately,
all hands on deck, engineering manager and VP notified within 15 minutes.

## SEV2 - Major

Significant degradation (e.g. elevated error rate crossing MAX_ERROR_RATE,
as described in monitoring_alerting.md) affecting a subset of customers.
Primary and secondary on-call engaged; engineering manager notified.
This is the severity level referenced in the March 12 2026 postmortem.

## SEV3 - Minor

Isolated issue affecting a small number of customers or an internal-only
system. Handled during business hours unless it risks escalating.

## SEV4 - Cosmetic

No customer impact. Logged and triaged in the next sprint planning.

## Postmortem Requirement

SEV1 and SEV2 incidents require a written postmortem within 5 business
days, following the same format as postmortem_2026_03_12.txt.

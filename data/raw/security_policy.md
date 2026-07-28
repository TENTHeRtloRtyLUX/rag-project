# Security Policy

## Secrets Management

All API keys, database credentials, and tokens are stored in Nimbus Vault,
never in source control or environment files committed to git. Rotate any
secret within 24 hours of an engineer leaving the team (see offboarding.md
for the full departure checklist).

## Access Control

Production access follows least-privilege. Engineers get read-only access
to production logs and metrics by default. Write access (the ability to
run `nimbus deploy rollback` or modify infrastructure) is granted only
after completing on-call rotation onboarding (see oncall_runbook.md).

## Incident Response for Security Events

If a deploy is suspected to have introduced a security vulnerability,
treat it as a SEV1 incident (see incident_severity_levels.md) regardless
of current error rates. Roll back immediately per deployment.md's
rollback procedure, then notify security@nimbuscloud.example within 1
hour.

## Audit Logging

All production access and rollback commands are logged to the audit
trail and retained for 1 year.

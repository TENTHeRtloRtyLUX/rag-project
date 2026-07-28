# Deployment Guide

## Overview

Nimbus Cloud services deploy via GitHub Actions to a staging Kubernetes
cluster (`nimbus-staging`), then to production (`nimbus-prod`) after manual
approval.

## Deploying to Staging

Merging to `main` automatically triggers a staging deploy. The pipeline:

1. Runs the full test suite
2. Builds a Docker image tagged with the commit SHA
3. Pushes to the internal registry at `registry.nimbus.internal`
4. Applies the Kubernetes manifest via `kubectl apply -k overlays/staging`

Staging deploys typically complete in 4-6 minutes.

## Deploying to Production

Production deploys require a release manager to approve the promotion in
the `#releases` Slack channel. Once approved, run:

```
nimbus deploy promote --env=production --version=<commit-sha>
```

This applies the same manifest to `nimbus-prod` with a canary rollout:
10% of traffic for 15 minutes, then full rollout if error rates stay below
the `MAX_ERROR_RATE` threshold (default 0.5%).

## Rollbacks

If error rates exceed the threshold, the canary auto-rolls-back. Manual
rollback: `nimbus deploy rollback --env=production`. This reverts to the
last known-good version within about 2 minutes.

## Config Keys

Deployment behavior is controlled via environment variables set in
`deploy-config.yaml`:

- `MAX_ERROR_RATE` — canary rollback threshold (default `0.005`)
- `CANARY_DURATION_SECONDS` — how long to hold at 10% traffic (default `900`)
- `DEPLOY_TIMEOUT_SECONDS` — max time before a stuck deploy is killed (default `1200`)

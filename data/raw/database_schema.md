# Database Schema Overview

## Core Tables

- `users`: engineer and customer accounts
- `deployments`: one row per deploy, including commit hash and rollback status
- `incidents`: one row per incident, linked to severity level (see
  incident_severity_levels.md) and the deployment that triggered it, if any

## Migrations

Schema migrations are bundled into the same GitHub Actions deploy pipeline
described in deployment.md. A migration that fails blocks the deploy
before it reaches canary.

## Backups

Full database backups run nightly at 03:00 UTC and are retained for 30
days. Point-in-time recovery is available for the last 7 days.

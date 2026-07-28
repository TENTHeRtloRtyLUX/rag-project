# Engineering Onboarding Guide

Welcome to Nimbus Cloud. This guide covers your first two weeks.

## Week 1: Environment Setup

Install the Nimbus CLI using `pip install nimbus-cli`. Authenticate with
`nimbus auth login`, which opens a browser window for SSO.

Your local development environment requires Python 3.11+ and Docker Desktop.
Clone the monorepo with `git clone git@github.com:nimbus/core.git` and run
`make bootstrap` to install dependencies and set up pre-commit hooks.

## Week 1: Access Requests

Request access to the following systems via the internal Access Portal:
- `nimbus-prod` AWS account (read-only by default)
- Staging Kubernetes cluster (`nimbus-staging`)
- PagerDuty (once you join an on-call rotation, see the On-Call Runbook)

Access requests typically take 1-2 business days to approve.

## Week 2: First Contribution

Pick a "good first issue" from the `core` repo. Open a draft PR early and
tag your onboarding buddy for review. All PRs require at least one approval
and passing CI before merge.

## Support Channels

- `#eng-onboarding` on Slack for setup questions
- `#platform-help` for infrastructure issues
- Office hours: Tuesdays 2-3pm with the Platform team

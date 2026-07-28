# Code Review Guidelines

## Required Approvals

All changes to production code require at least one approval before
merge. Changes touching the deployment pipeline (see deployment.md)
require two approvals.

## Style

Follow the conventions in api_style_guide.md for any change touching
public API endpoints. Reviewers should flag style-guide violations
before approving.

## Philosophy

Per design_principles.html's "Prefer Boring Technology" principle,
reviewers should push back on introducing new frameworks or dependencies
without a clear justification for why existing, well-understood tools
are insufficient.

## Review Turnaround

Reviewers are expected to respond within 1 business day. If a PR sits
unreviewed for more than 2 business days, the author should ping the
team channel directly.

# Internal API Style Guide

## Naming

Endpoints use plural nouns and kebab-case: `/v1/user-accounts`, not
`/v1/userAccount`. Path parameters are singular: `/v1/user-accounts/{id}`.

## Versioning

All endpoints are versioned in the path (`/v1/...`). Breaking changes
require a new version; additive changes (new optional fields) do not.

## Error Responses

All errors return a consistent shape:

```json
{
  "error": {
    "code": "RESOURCE_NOT_FOUND",
    "message": "human-readable description",
    "request_id": "uuid"
  }
}
```

Common error codes: `RESOURCE_NOT_FOUND` (404), `VALIDATION_FAILED` (422),
`RATE_LIMITED` (429), `DB_POOL_EXHAUSTED` (503, see On-Call Runbook).

## Pagination

List endpoints use cursor-based pagination: `?cursor=<opaque>&limit=50`
(max `limit` is 200). Response includes `next_cursor: null` when exhausted.

## Authentication

Internal services authenticate via mTLS. External-facing endpoints require
a bearer token obtained through the `/v1/auth/token` endpoint, valid for
1 hour, refreshable via `/v1/auth/refresh`.

---
name: factory-api
description: Server-side API guidance on contracts, validation, authentication, authorization, errors, logging and external services, with Node.js and Express notes. Use when adding or changing endpoints, server handlers, logging or integrations. Do not use for work limited to the browser.
---

# Server APIs

Follow the project's existing routing, error format, validation library and layering. Consistency with
neighboring endpoints matters more than a preferred style.

## Contract

- Settle request, response, status codes and error shape before writing the handler, and record any
  that another part of the story depends on.
- Return a deliberate shape, not a database record, so internal or private fields cannot leak.
- Keep existing consumers working: add optional fields rather than renaming, removing or changing the
  meaning of one. Search for callers first.
- Bound every list with a limit and a stable order.

## Each request, in order

1. **Authenticate**: establish who is calling from a verified session or token.
2. **Validate**: parse body, query, path and headers into expected types and ranges. Reject unknown
   input that would be written to storage, and limit sizes and uploads.
3. **Authorize**: check this caller may do this to this record. Load records by owner or tenant as
   well as identifier. Never trust a user, role, price or owner sent by the client.
4. **Act**, in a service or domain function that does not depend on the web framework where the
   project separates them.
5. **Respond** with the agreed shape.

## Errors

- Separate expected failures (400, 401, 403, 404, 409, 422) from unexpected ones (500).
- Give clients a stable code and a safe message. Log the detail on the server without passwords,
  tokens or personal data.
- Do not swallow an error or return success after a partial failure.

## Security

- Use parameterized queries. Never build SQL, shell commands or file paths from input.
- For URLs supplied by users, allow only expected hosts before fetching.
- Use the project's password hashing and session handling; do not write your own. Compare secrets in
  constant time and verify webhook signatures against the raw body.
- Protect cookie-authenticated changes against cross-site requests, keep CORS to known origins, and
  rate-limit login and expensive endpoints.
- Read secrets from the environment, and fail at startup if a required one is missing.

## External services and repeated requests

- Set a timeout on every call. Retry only safe or idempotent operations, a few times with increasing
  delay.
- Make operations that may be repeated, such as payments, webhooks and jobs, idempotent with a key or
  a unique constraint.
- Do not hold a database transaction open during a network call.
- Decide what the user gets when the service is down.
- For work too slow or unreliable for the request use `factory-background-jobs`, and for caches and
  rate limits `factory-caching`.

## Logging and monitoring

- Use the project's logger with structured fields. Give each request an identifier and pass it to jobs
  and outside calls, so one failure can be followed.
- Log an error once, where it is handled, with what was attempted and the record identifiers. An
  expected rejection is not an error-level event.
- Record duration and outcome for requests and outside calls. Judge slowness by the slowest few percent,
  not the average.
- Keep a cheap "running" check separate from a "ready" check that covers essential dependencies.

## Node.js and Express

- Express 4 does not catch a rejected promise from an async handler; forward it to `next`. Express 5
  does. Check the installed version.
- Register the error handler last, with four arguments, and return after sending a response.
- Keep long CPU work off the event loop. Handle stream errors, and close servers and connections on
  shutdown.

## Tests

Test through the HTTP layer where the project supports it: success, invalid input, not signed in,
signed in but not allowed, missing record, and conflict or repeat where relevant.

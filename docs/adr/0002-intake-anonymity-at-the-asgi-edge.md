# ADR-0002: Anonymise intake requests at the ASGI edge

Status: accepted
Date: 2026-12-19

## Context

Rule H3 says the server does not log IP addresses or user agents on intake routes. The data can reach a log through several paths:

1. uvicorn's access log, which writes the client address of every request (and with `--proxy-headers`, the address taken from `X-Forwarded-For`);
2. the reverse proxy's access log, if one is configured;
3. any application code that reads `request.client` or the headers and copies them somewhere: a log line, an exception message, an audit record, a rate limiter.

A logging filter only covers the first path. The third is the one that grows over time, as features are added by people who may not remember H3.

## Decision

Remove the data from the request before any application code sees it. `PuenteApp.__call__` calls `scrub_scope` on every request. For paths under `/reportar` and `/estado` (matched on whole segments, case-insensitively) it sets `scope["client"]` to `None` and drops `User-Agent`, `Referer`, `Forwarded`, `X-Forwarded-For`, `X-Real-IP` and similar headers, and the `Sec-CH-UA*` client hints.

The change is made in place on the scope dict. That detail matters: uvicorn keeps a reference to the same dict and reads `client` from it when it writes the access line after the response, so its log shows an empty client too.

Two more layers sit behind it. A filter on the `uvicorn.access` logger blanks the client field and strips the query string on the same routes, in case the app is ever wrapped by something that copies the scope. The Caddy configuration (`deploy/Caddyfile`) has no `log` directive, so Caddy writes no access log.

The prefixes are a constant in `puente/web/privacy.py`, not a setting, so no deployment can switch H3 off through configuration.

## Consequences

- Code on intake routes cannot rate-limit or block by IP address. Abuse control for the intake form (Phase 3) has to work without it: form tokens, size limits, a review queue that tolerates junk, or limits kept in memory at the proxy and never written to disk. The threat model (Phase 6) has to settle which of these to use.
- `Accept-Language` and cookies are kept, because language selection and CSRF tokens need them. Both add to a browser fingerprint, so Phase 3 should keep cookies first-party, short-lived and free of identifiers.
- Staff routes under `/revision` keep client addresses for now, since failed staff logins are worth watching. The threat model should confirm this.
- The protection is tested at four levels: unit tests on the scrub and the filter, a probe route that shows handlers receive no client data, a real uvicorn server whose captured logs are searched for the forwarded address and a canary User-Agent (with a public-route control that proves the capture works), and a CI job that repeats the check on the built Docker image.

## Alternatives considered

**A logging filter alone.** Cheap, but it protects only the logs someone remembered to filter and does nothing about application code.

**`--no-access-log`.** Operators lose the access log for every route, and application code can still read the address.

**A Starlette middleware added with `app.add_middleware`.** Starlette always places its own error middleware outside user middleware, so the request would not be scrubbed first. Overriding `__call__` puts the scrub at the very top of the chain.

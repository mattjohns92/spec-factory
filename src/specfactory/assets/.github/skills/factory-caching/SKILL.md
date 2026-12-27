---
name: factory-caching
description: Caching and rate-limiting guidance on what to cache, keys, expiry, invalidation, stampedes, HTTP and browser caches, and Redis. Use when adding, changing or debugging a cache, Redis or a rate limit. Do not use for ordinary in-memory variables or for job queues.
---

# Caching and Rate Limits

A cache is a second copy that will sometimes be wrong. Add one for a measured need, after fixing the
slow query or repeated call behind it.

## Decide first

- State how old the data may be, who may see it, and what happens when the cache is empty or down.
- Do not decide permissions, balances, stock or payments from a cached value. Read the source.
- Choose the simplest layer that works: HTTP caching, the framework's cache, memory in one process, then
  a shared store such as Redis. Memory in one process differs between instances and is lost on restart;
  give it a size limit.
- Adding Redis or another new service is an architecture decision: return it to Factory Lead unless the
  plan covers it.

## Keys and values

- Put everything that changes the answer in the key: tenant, user or role, language, filters, page and a
  version for the stored shape. A missing user or tenant leaks one person's data to another.
- Normalize inputs so equal requests share a key, and never let raw input create unlimited keys.
- Distinguish "not cached" from a cached empty, zero or false value. Cache "not found" only briefly.
- Treat a value that cannot be read, or has an old shape, as a miss.

## Freshness

- Give every entry an expiry, even when it is also invalidated.
- After a write, commit first and then delete the entry; deleting is safer than updating it. A slow
  reader can still store an old value just afterwards, so the expiry limits the damage.
- List every write path that affects the entry, including jobs, imports and admin tools, and every
  derived list or total.
- Stop many requests rebuilding one entry together: share a single rebuild, vary expiry times slightly,
  or serve the old value while refreshing.

## Failure

Use a short timeout. If the cache is unavailable, read the source, unless that load would take the source
down too; then limit it. A failed cache write must not fail the user's request.

## HTTP and browser

- Send `Cache-Control: private` or `no-store` for personal responses. A shared cache or CDN must never
  store them.
- Give files with a content hash in the name a long `immutable` lifetime. Make HTML revalidate, so a
  release is picked up. Use `Vary` or a separate URL when the response depends on a header.
- Framework defaults differ between versions, notably in Next.js. Check the installed version and state
  the intended behavior explicitly.
- In client data libraries, invalidate the affected queries after a change, and clear user data on
  sign-out. Version service worker caches and remove old ones.

## Redis

- Set the value and its expiry in one command. For a counter, use a script that increments and,
  only when it creates the key, sets the expiry. Separate commands can leave a key that never expires, and
  renewing the expiry on every request never releases a busy caller.
- Several commands are not atomic together. Use a transaction or a script.
- Use `SCAN`, never `KEYS`, on a live server. Do not run `FLUSHALL` or `FLUSHDB` on a shared one.
- A cache wants an eviction policy; a queue needs `noeviction`. Numbered databases share memory and that
  policy, so use separate instances.
- A lock needs a unique token, an expiry, and a release that checks the token. It can expire while its
  holder is still working, so protect correctness with a database constraint or version check too.
- Pub/Sub messages are lost by a disconnected subscriber. Use streams or a queue when delivery matters.

## Rate limits

- Count in a shared store or at the gateway. Counters in one process reset on deploy and multiply with
  each instance.
- Limit signed-in callers by account and others by address. For sign-in, limit by both the account and
  the address. Take the address from a forwarded header only when a trusted proxy sets it.
- Check the limit before the expensive work. Return 429 with `Retry-After`.
- Decide whether requests pass or fail when the store is down, and prefer failing for sign-in and paid
  operations.

## Tests

Cover a miss, a hit, the value after each write path, two different users, expiry with a controlled
clock, and the cache being unavailable. Use a separate key prefix or instance for tests.

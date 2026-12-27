---
name: factory-postgres
description: PostgreSQL guidance on types, indexes, query plans, locking, safe schema changes, connection pooling and row-level security, including hosted services such as Supabase. Use when changing a PostgreSQL schema, query, index or migration. Do not use for other databases.
---

# PostgreSQL

Check the server version and whether connections go through a pooler before relying on a feature. Use
`factory-data` as well for general schema and migration planning.

## Types and constraints

- Use `timestamptz` for moments, `numeric` or integer minor units for money, and `text` unless a length
  limit is a real rule. Use `bigint` identity columns for growing tables. Random UUID keys scatter index
  writes; prefer a time-ordered UUID when the table is large.
- Put rules in the database: `NOT NULL`, `CHECK`, foreign keys and unique constraints.
- A unique constraint allows many nulls unless declared `NULLS NOT DISTINCT` (version 15 and later). Use
  a partial unique index for rules such as one active row per account.
- Keep fields you filter, join or constrain as columns. Use `jsonb` for data that really varies.

## Indexes and queries

- Foreign key columns are not indexed automatically. Index them when you join on them or delete parents.
- In a combined index put equality columns first, then the range or sort column. One index on `(a, b)`
  also serves filters on `a`.
- Use a partial index for a small active subset, GIN for `jsonb` containment and full-text search, and a
  trigram index for `ILIKE '%term%'`.
- Read the plan with `EXPLAIN (ANALYZE, BUFFERS)` on realistic data. It runs the statement, so wrap a
  write in a transaction and roll back. A sequential scan of a small table is normal.
- Page long lists by the last seen key with a unique tie-breaker, not by a large `OFFSET`.
- `NOT IN` with a subquery that returns a null matches nothing; use `NOT EXISTS`.

## Concurrency

- The default isolation level lets two requests read the same value and both write. Use one atomic
  `UPDATE ... WHERE`, a unique constraint with `ON CONFLICT`, or `SELECT ... FOR UPDATE`.
- `ON CONFLICT DO NOTHING RETURNING` returns no row when there was a conflict. Handle that case.
- Lock rows in a consistent order. On a deadlock (`40P01`) or serialization failure (`40001`), retry the
  whole transaction a limited number of times.
- After an error a transaction is unusable until it is rolled back, or rolled back to a savepoint.
- Never leave a transaction open while waiting for a user or another service.

## Changing a live schema

- Most `ALTER TABLE` forms block reads and writes, and one waiting for its lock blocks everything queued
  behind it. Set a short `lock_timeout` and retry.
- Adding a column with a constant default is fast from version 11. A volatile default, and most type
  changes, rewrite the table.
- Build indexes on busy tables with `CREATE INDEX CONCURRENTLY`. It cannot run inside a transaction, so
  check how the migration tool is told that. A failed build leaves an invalid index to drop first.
- Add a foreign key or check as `NOT VALID`, then `VALIDATE CONSTRAINT` in a later transaction. From
  version 12, a validated `CHECK (col IS NOT NULL)` lets `SET NOT NULL` skip the full scan.
- Values can be added to an enum but not removed, and a new value cannot be used in the transaction that
  adds it. A check constraint or lookup table suits values that change.
- Backfill in batches, each committed separately, outside the schema migration.

## Connections

- Every connection costs server memory. Instances multiplied by pool size, plus workers and tools, must
  stay below the server limit. In serverless use an external pooler and a very small pool.
- With transaction pooling (PgBouncer, or a hosted pooler), session state may be lost or may reach
  another client: `SET`, session advisory locks, `LISTEN` and, in some setups, prepared statements. Run
  migrations over a direct connection.
- Set a tenant or user for policies only inside the transaction that uses it, with `SET LOCAL` or
  `set_config(..., true)`. A plain `SET` can apply one customer's identity to another's query.
- Set a statement timeout for web requests.

## Row-level security

- Once enabled, a table with no policy returns nothing. An insert policy needs `WITH CHECK`; an update
  policy without one reuses its `USING` condition.
- Table owners, superusers and roles with `BYPASSRLS` skip policies, so test as the role the application
  uses. Supabase's service or secret key skips them too: keep it on the server.
- Views run with their owner's rights unless created with `security_invoker` (version 15 and later).
- Index the columns that policies use, and wrap a stable call such as `auth.uid()` in a `SELECT` so it
  is not repeated for each row.

## Tests

Use a real PostgreSQL of the project's major version, not SQLite. Cover the constraint, two writers at
once, the migration over existing rows, and each policy as both an allowed and a denied user.

---
name: factory-orm
description: Guidance for database toolkits and their migrations, covering Prisma, Drizzle, Kysely, SQLAlchemy with Alembic, and the Django ORM. Use when changing models, queries, transactions or migrations through one of these. Do not use for hand-written SQL alone or for Mongoose.
---

# ORMs and Migration Tools

Read only the section for the tool in use, after the common rules. These tools change between major
versions: check the installed version and copy the project's existing setup. Use `factory-data` or
`factory-postgres` as well when the schema design or the database itself is the difficult part.

## With any tool

- Look at the SQL produced for anything new, large or slow. Load related records in one query or a
  batch, never one query per item in a loop.
- Select only the fields needed, and return a deliberate shape. Never pass a request body straight into
  a create or update.
- Inside a transaction use only the transaction's client or session. Another client runs outside it.
- Read every generated migration before applying it. Most generators see a rename as a drop and an add,
  which loses the data.
- Never run a migration against production yourself; the project's release process does that. Return a
  migration that drops or rewrites stored data to Factory Lead unless the approved plan covers it.
- Commit migration files with the model change, and never edit one that has run elsewhere.
- Tools that push or synchronise the schema without a migration file are for throwaway databases only.
- Types describe what the code expects, not what older rows contain.

## Prisma

Check the version first. Version 8 is a rewrite with a different client, commands and error codes, so
examples for one do not work in the other. Do not upgrade as part of other work.

**Up to version 7 (`@prisma/client`)**

- `undefined` in a filter means "no condition". `deleteMany({ where: { ownerId: undefined } })` deletes
  every row, and a `findFirst` can return another user's record. Validate identifiers first.
- `migrate dev` is for a local database only: it can offer to reset it. `migrate deploy` is the command
  for shared databases. Use `migrate dev --create-only` to correct the SQL first, for example to turn a
  drop and add into a rename, or keep the old column with `@map`.
- Interactive transactions time out after five seconds by default.
- `updateMany` and `deleteMany` return a count. Check it: zero is how a failed conditional update shows.
- Handle `P2002` (unique conflict), `P2025` (not found) and `P2034` (write conflict, safe to retry).
- Put `CREATE INDEX CONCURRENTLY` alone in its own migration, and add `@@index` for relation columns on
  PostgreSQL.
- `$queryRaw` as a tagged template is parameterized. `$queryRawUnsafe` is not.

**Version 8 and later (`db.orm`)**

- `where` in `db.orm` refuses an `undefined` value, but `with()` and `optionalFilters()` drop it and
  match more rows. `db.sql` does not check, and runs an update or delete with no `where`.
- Create migrations with `migration plan`, read them, run `migration.ts` with `node` after editing it,
  and preview with `db migrate --dry-run`.
  `db update` changes a database without a migration and can lose data: local databases only.
- On PostgreSQL one `db migrate` run is one transaction, so it cannot build an index concurrently. An
  index on a large, busy table needs a separate step agreed with Factory Lead.
- Transactions have no time limit unless you set one. `db.transaction` does not nest: pass `tx` to
  helpers.
- `updateFirst` and `deleteFirst` change one match, arbitrary without `orderBy`, and return `null` when
  none matches.

**Any version**

- `BigInt` cannot go into JSON directly, and decimals lose their fixed places. Convert both deliberately.
- Create one client for each process, including across development reloads. In serverless, limit the
  pool and use a pooler.

## Drizzle and Kysely

- Drizzle: use `generate` then `migrate` for shared databases and `push` only for a local one. Answer
  the rename question carefully.
- An `update` or `delete` without `where` affects every row in both. In Drizzle an `undefined` condition
  is ignored, so check required values before building the filter.
- The `sql` template parameterizes values. `sql.raw` does not.
- PostgreSQL `numeric` values usually arrive as strings, and so do `bigint` values in Kysely with
  the usual driver. In Drizzle you choose the `bigint` mode. Convert deliberately.
- Kysely: write migrations against `Kysely<any>`, so later type changes do not break old ones, and
  regenerate the database types after a schema change.

## SQLAlchemy and Alembic

- Autogenerate misses or misreads renames and some constraint, type and default changes. Compare its
  output with the intended change, and keep a single migration head.
- Use one session per request or job, close it, and roll back after an error.
- Choose eager loading (`selectinload` or `joinedload`) for relations you will read. With an async
  session, lazy loading fails outright.
- Bulk updates and deletes do not run per-object events or refresh every object already loaded.

## Django

- Use `select_related` for single relations and `prefetch_related` for many.
- `update()`, `bulk_create()` and `bulk_update()` skip `save()` and its signals, and `auto_now` fields
  are not set by `update()`.
- Use `F()` for counters and `select_for_update()` inside `atomic()` for a read followed by a write.
- In data migrations use `apps.get_model`, never an imported model, and supply a reverse step.
- For an index on a busy PostgreSQL table use `AddIndexConcurrently` in a migration with
  `atomic = False`.
- Start jobs and send messages with `transaction.on_commit`.

## Tests

Run against the same database engine as production, with the real migrations applied. Cover an empty or
missing filter value, a conflict, a rollback part way through, and the migration over existing rows.

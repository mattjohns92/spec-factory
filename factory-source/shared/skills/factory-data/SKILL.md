---
name: factory-data
description: Database and persistence guidance on schemas, queries, transactions and safe migrations, with SQLite, MySQL, MariaDB and MongoDB notes. Use when changing stored data, schemas, queries, indexes or migrations. Do not use for in-memory state or browser caches.
---

# Data and Persistence

Existing data is the constraint. Before changing anything, look at the current schema, the code that
reads and writes it, and what real records may contain, including old shapes and nulls. For PostgreSQL also use
`factory-postgres`, and for an ORM or its migrations `factory-orm`.

## Schema

- Let the database enforce what must always be true: required values, uniqueness, references and
  allowed ranges. A check in application code alone can lose a race.
- Store money as integer minor units or an exact decimal, and times in UTC. Store a date without a
  time as a date.
- Decide what happens to related records on delete.

## Queries

- Select the fields and rows needed, with a limit and a stable order for lists.
- Avoid one query per item in a loop; fetch related data together.
- Add an index for a real filter, join or sort, and confirm it with the query plan. Every index slows
  writes.
- Pass values as parameters.

## Consistency

- Put writes that must succeed together in one transaction, and keep it short.
- Avoid read, change, write without protection. Use an atomic update, a version check or a lock, and
  decide what the losing request sees.
- Update caches and derived records with the source, or mark them stale.

## Migrations

- Use the project's migration mechanism. Add a new migration and never edit one that may already have
  run elsewhere.
- For a change that running code depends on, expand first (add the new form), move data and code, and
  remove the old form later.
- Make data changes safe to stop and run again, in batches when the table is large. Count records
  before and after.
- Test against a copy with realistic old data as well as an empty database.
- State how to go back. If a step cannot be reversed, say so and confirm a backup exists.
- Dropping or rewriting stored data is destructive: return to Factory Lead for explicit owner approval
  unless the approved plan already covers it. Never run a migration against production.

## SQLite

- Foreign keys are off by default in SQLite itself, though some drivers turn them on. Check the
  setting on each connection.
- One writer at a time: set a busy timeout and keep write transactions short. With WAL mode, back up
  with the backup API or `VACUUM INTO`, not by copying the main file alone.
- `ALTER TABLE` is limited. To rebuild a table, turn foreign key enforcement off before starting the
  transaction (it cannot be changed inside one, and dropping the old table can otherwise delete child
  rows), follow the documented steps, run `PRAGMA foreign_key_check`, then turn enforcement back on.
- Declared types are not enforced unless the table is `STRICT`.

## MySQL and MariaDB

- Check which one and which version: upsert, JSON and online schema-change syntax differ.
- Schema changes commit immediately, even inside a transaction. A migration that fails part way leaves
  the earlier statements applied, so keep each one small and check the state before running it again.
- Use InnoDB and `utf8mb4`. The older `utf8` cannot store every character. Keep strict mode on, or
  invalid values may be changed silently.
- The usual text comparison ignores case, which affects unique values and lookups.
- On a deadlock, retry the whole transaction. Do not read from a replica straight after a write.

## MongoDB and Mongoose

- Documents may have any older shape. Handle missing fields, or migrate and verify.
- Check that each filter value from a request is the expected primitive type, so an object such as
  `{"$ne": null}` cannot act as an operator. Mongoose schema casting alone does not prevent this;
  `sanitizeFilter` helps.
- `findOneAndUpdate` and `updateOne` skip schema validators unless `runValidators` is set, and do not
  run `save` hooks.
- A `unique` option creates an index; it is not a validator. Handle the duplicate key error.
- Multi-document transactions need a replica set, and every operation must receive the session.
- Use `lean()` for read-only results, and bound arrays that can grow without limit.

## Tests

Prefer a real test database to a mock. Cover the constraint, the conflicting write, and records in the
old shape.

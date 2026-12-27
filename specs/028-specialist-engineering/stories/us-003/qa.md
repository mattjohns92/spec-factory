# QA: US-003 Skills for other databases and operations

**Verdict**: Pass after one focused re-check; no open blocking findings (independent QA Engineer, read-only, 2026-12-28)

- All four acceptance scenarios and the quickstart steps pass.
- Fresh installs and v0.8.0 refreshes (claude, copilot, both) were exercised: accepted, declined, repeated, and with a user file already at a new skill path. User files, constitution, settings and preferences were unchanged. The driver skips the Spec Kit prerequisite check.
- For six representative tasks, judged from the descriptions alone, the expected skills would load.
- All 76 shared skill copies matched their sources at the re-check.

| Finding | Severity | Disposition |
| --- | --- | --- |
| G1 The caching skill did not return new infrastructure to Lead | Blocking | Fixed; re-checked |
| G2 The `factory-api` description omitted logging | Minor | Fixed |
| G3 The `factory-data` description omitted MariaDB | Minor | Fixed |
| G4 Drizzle `bigint` behaviour was described as Kysely's | Minor | Fixed |
| R1 A project moving from Prisma 7 to 8 may run both, with version 7 as `prisma7` | Minor | Not changed |
| R2 Prisma 8 needs an edited `migration.ts` to be run with `node` | Minor | Fixed after the re-check |

A user file already at a new skill path is kept, and refresh then ends "Incomplete" until the user moves it. This is existing behaviour.

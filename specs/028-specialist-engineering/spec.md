# Feature Specification: Specialist Engineers and Adaptive Engineering Skills

**Feature Branch**: `028-specialist-engineering` (to be created locally when implementation starts)
**Created**: 2026-12-28
**Status**: Approved by the owner on 2026-12-28, with parallel implementation removed and no paid live runs (see Owner Decisions)
**Input**: The owner brief "Feature Request - Adaptive Engineering & Specialist Agents" (2026-12-28).

**Governing principle**: Better first-pass implementations, not more agents. One capable Engineer is the default; a specialist is used only when it helps the story. Quality, completeness and minimal owner intervention rank above speed.

## Owner Decisions (2026-12-28)

- **Copilot Lead profile size** (E6): separate work; this feature only avoids growing it.
- **Parallel implementation**: left out. The owner was content to drop it if it was judged too dangerous. Lead judged that it is: neither provider enforces file ownership in a shared checkout, and rework costs more than sequencing (E1, E2). Specialists on one story work one after the other. Sections 5 and 13.7 of the brief are therefore not delivered, and the sequential route is the only one.
- **Database and operations skills** (added 2026-12-28, after US-002 was presented): the owner does not always use a MERN stack and asked for PostgreSQL, Prisma, caching, background jobs and similar topics before release, again using ECC for ideas. Delivered as US-003.
- **Paid live runs**: not required. Agent behaviour is verified by text and tests, reported as unverified live, and corrected after release if a problem appears.

## Evidence Baseline (inspected 2026-12-28, read-only)

| # | Finding | Evidence | Basis |
| --- | --- | --- | --- |
| E1 | 19 recorded stories contain 42 remediation cycles; 3 stories had none. | Execution reports of three of the owner's applications (13, 5 and 1 stories) | observed |
| E2 | 33 of the 42 cycles were incorrect implementation (14), unmet criterion (12) or regression (7). These are the causes specialist guidance can plausibly reduce. | Same reports | observed |
| E3 | Only `Engineer` implements. Nothing distributed gives it technology-specific guidance. | Distributed profiles and skills, both providers | observed |
| E4 | The owner's applications mostly use React with TypeScript, framework-free browser JavaScript, Node.js with Express, MongoDB (Mongoose) or SQLite, Playwright and Vitest or Jest, and Python. Next.js is used by one application. | Manifests and source of nine applications | observed |
| E5 | Existing analytics already handle overlapping specialist time, but recognise a fixed list of roles and count only `engineer` as Engineering. | `scripts/factory_events.py` | observed |
| E6 | The distributed Copilot Factory Lead profile is 36,847 characters. GitHub documents a 30,000-character maximum for an agent prompt. The effect in the runtimes the owner uses is unknown. | Packaged profile; GitHub custom agents reference | observed / effect unknown |

## Everything Claude Code (ECC) Findings

Reviewed at commit `88e768f5966094ce7ee163d205ce61c0a566ae31` (MIT licence, active, 329 skills at that commit). A sample of its files was read; nothing was installed or run.

| ECC idea | Existing Factory position | Decision |
| --- | --- | --- |
| On-demand skills found by their description | Same native mechanism, used only for process skills | **Adopt** for technical skills |
| Framework and domain skills (React, API, database, Python, E2E) | None | **Adapt**: original, much shorter text. The ECC versions sampled are mostly 10,000 to 20,000 characters, largely example code the models already know |
| PostgreSQL, MySQL, Prisma, migration, Redis and Celery skills, and the caching, queue and logging parts of `backend-patterns` (read for US-003) | None before US-003 | **Adapt**: original text covering the same subjects. Not adopted: the in-memory job queue, which loses work on restart; numbered Redis databases as isolation, since they share memory and eviction; and its Prisma version details. Prisma, PostgreSQL, BullMQ and Celery points were checked against the vendors' documentation on 2026-12-28; Prisma 8, a rewrite newer than the ECC text, has its own section |
| Contract-first frontend and backend work | Plans may state interfaces; no handoff rule | **Adapt** as a short rule for work passed between specialists |
| Giving subagents only what they need, and letting them look up the rest | `factory-handoff` already asks for bounded assignments | **Adapt** with a small addition |
| Many language reviewers and build resolvers | Code Reviewer, QA, Engineer | **Reject**: duplication |
| Orchestration, team and worktree tooling, hooks, continuous learning, memory, model routing, evaluation | Excluded by the brief or the constitution | **Reject** |

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The right Engineer with the right expertise (Priority: P1)

Factory Lead assigns each story to the general-purpose Engineer, a Frontend Engineer or a Backend Engineer without asking the owner. When a story genuinely needs both specialists, they work one after the other from an agreed contract. The assigned Engineer loads only the technical skills that match the project and the task, and otherwise follows the same scope, safety and verification rules as today's Engineer.

**Why this priority**: It carries the quality benefit.

**Independent Test**: Install and refresh into disposable copies for both providers, and check the delivered profiles, skills and Lead guidance against the scenarios below.

**Acceptance Scenarios**:

1. **Given** a small change, ordinary bug, script, CLI, configuration or tightly coupled full-stack story, **Then** Lead assigns the general-purpose Engineer alone.
2. **Given** a story that is mainly user-facing, **Then** Lead assigns the Frontend Engineer, who implements the approved UX design, does not redesign unrelated areas, and exercises the applicable user journeys before handing off.
3. **Given** a story that is mainly server-side or data work, **Then** Lead assigns the Backend Engineer, who stays within the approved architecture, protects existing data, and verifies the business rules, contracts and failure conditions that apply.
4. **Given** any assignment, **Then** the owner is not asked which Engineer to use, and Lead records the choice with a one-line reason in the story's existing records.
5. **Given** a React task, **Then** the Engineer loads the matching frontend skills and does not load Python, database or other unrelated skills. A task that needs no technical skill loads none.
6. **Given** a project with its own skill or instructions for the same subject, or a stronger rule, **Then** the project's version prevails.
7. **Given** a blocking finding, **Then** the correction goes to the Engineer suited to the affected code, as part of one consolidated remediation.
8. **Given** an installation without the specialists, **Then** Lead uses the general-purpose Engineer and recommends `specfactory refresh`.
9. **Given** a story that needs both specialists, **Then** Lead records the shared contract in the story's existing plan or task records first, only one Engineer edits at a time, the last one integrates and runs story verification once, and QA and Code Review examine the integrated story once.
10. **Given** an existing model preference for `engineer`, **Then** both specialists use it unless the owner sets one for them.

---

### User Story 2 - Reports show whether this helps (Priority: P2)

The existing execution report distinguishes the three Engineering roles, integration work, and which reviewer found the problems behind each remediation.

**Why this priority**: The owner wants evidence that specialists reduce rework. Most of the measurement already exists.

**Independent Test**: Generate reports from fixture records with known expected values, including records made before this feature.

**Acceptance Scenarios**:

1. **Given** work by several Engineering roles, **Then** the report shows dispatches, time, remediation and check time for each role and for Engineering as a whole.
2. **Given** Engineering intervals that overlap in the records, **Then** the report shows cumulative Engineering time, elapsed time with any Engineer active, and time with two or more active, without counting overlap as elapsed time.
3. **Given** a recorded integration assignment, **Then** its time is shown separately from implementation and remediation.
4. **Given** a remediation cycle recorded with the role that found the problem, **Then** the report counts cycles by that role; without it, the value is "not recorded".
5. **Given** older records, **Then** reports still generate with unchanged existing values.

### User Story 3 - Skills for other databases and operations (Priority: P2)

Engineers can load short guidance for PostgreSQL, ORMs and their migrations, caching with rate limits, and background jobs, and find MySQL and logging notes in the existing data and API skills.

**Why this priority**: The owner's applications are not all built on MongoDB, and several could use caching and background work.

**Independent Test**: Check the delivered skills, descriptions and Engineer profiles for both providers, and install and refresh them in disposable repositories.

**Acceptance Scenarios**:

1. **Given** a project using PostgreSQL, or Prisma, Drizzle, Kysely, SQLAlchemy or Django, **Then** a matching skill exists and its description states when to use it and when not to.
2. **Given** work on a cache, Redis, a rate limit, a queue, a worker or a schedule, **Then** a matching skill exists, and adding new infrastructure is still returned to Lead unless the plan covers it.
3. **Given** a project using MySQL or MariaDB, or work on logging and monitoring, **Then** the data and API skills cover the main points.
4. **Given** a new or existing installation, **Then** install and refresh deliver the new skills for both providers under the same protections as US-001.

### Edge Cases

- **A project matches no curated skill** (another language, for example): the Engineer works from the project's own code and conventions. No skill is invented or downloaded.
- **A specialist finds the story needs work on the other side**: a small, necessary change inside the assignment is made; anything larger returns to Lead.
- **The agreed contract proves wrong**: the Engineer returns to Lead, who updates it before work continues.
- **A customised Engineer profile in an application**: refresh keeps its existing protections and does not overwrite it.

## Requirements *(mandatory)*

### Specialists and selection (US-001)

- **FR-001**: The distributed Factory MUST provide Frontend Engineer and Backend Engineer roles for Claude Code and GitHub Copilot, and MUST keep the general-purpose Engineer.
- **FR-002**: The specialists MUST carry the same scope, safety, verification, bug-fixing and reporting rules as Engineer, with the same tools and no additional permission.
- **FR-003**: Lead MUST choose the smallest effective engineering team from the nature of the work, coupling, shared files, risk and coordination cost, default to one Engineer, and not ask the owner.
- **FR-004**: Specialist guidance MUST be short and aimed at the observed causes of rework (E2): understanding the criteria, completeness, edge and failure cases, and regressions. It MUST NOT add a checklist, a gate or an independent QA pass inside Engineering.
- **FR-005**: Corrections MUST go to the suitable Engineer within the existing consolidated remediation.

### Technical skills (US-001)

- **FR-006**: The Factory MUST distribute a small curated set of technical skills covering the technologies in E4. Each MUST be concise, original, and limited to decisions and common mistakes rather than tutorials.
- **FR-007**: Skills MUST be selected through each provider's native discovery from project dependencies, languages, the task and the affected files. Only matching skills are loaded, and no custom selection framework is added.
- **FR-008**: Project instructions, project skills, constitutions and approved designs MUST prevail over Factory technical skills.
- **FR-009**: External sources MUST be recorded with origin, pinned version, licence and what was used. No external text or code is copied without that record and its licence notice.

### Work shared between specialists (US-001)

- **FR-010**: Only one Engineer MUST edit a story's working tree at a time. When two specialists contribute, the shared contract (request and response shapes, error behaviour, shared types) MUST be recorded in the story's existing artifacts before the first starts.
- **FR-011**: An Engineer MUST NOT change the agreed contract without returning to Lead.
- **FR-012**: Story verification, QA and Code Review MUST run on the integrated story. This feature adds no specialist-level approval or review cycle.
- **FR-013**: Feature-completion and release verification, and all existing risk-based rules, MUST remain in force.

### Context (all stories)

- **FR-014**: Engineering assignments MUST contain the objective, relevant approved requirements, needed interfaces, file boundaries, likely skills and expected verification, and point to other material instead of including it.
- **FR-015**: The feature MUST NOT lengthen the packaged Copilot Lead profile (E6).

### Analytics (US-002)

- **FR-016**: The existing report and multi-story comparison MUST recognise the new roles and show the measures in User Story 2, stay compatible with existing records, and never estimate a value. No new analytics system is added.

### Distribution (all stories)

- **FR-017**: All changes MUST reach new and existing applications through the existing install and refresh mechanism, and MUST leave constitutions, project instructions, user settings and customised files intact.
- **FR-018**: Provider limitations MUST be documented, and behaviour not exercised in a provider's runtime MUST be reported as unverified.

## Success Criteria *(mandatory)*

- **SC-001**: The delivered guidance for both providers gives one unambiguous assignment for each representative case: a small change, a frontend story, a backend story, a full-stack story needing both, a tightly coupled story and a remediation. None involves asking the owner.
- **SC-002**: Every technical skill states when to use it and when not to, stays within the planned size, and is reachable by all three Engineers in both providers.
- **SC-003**: The guidance permits only one Engineer editing at a time and one story verification, QA and Code Review for the integrated story.
- **SC-004**: Fixture reports match exact expected values, and older fixtures keep their existing values.
- **SC-005**: Install and refresh deliver every new file for both providers, with constitution and user settings byte-identical, and the repository's test suite has no new failure.
- **SC-006** (after release, not an acceptance gate): the next three to five application stories are compared with E1 and E2 on remediation cycles by reason, first-pass acceptance, Engineering time and escaped defects. Fewer cycles count as success only if escaped defects do not rise.

## Out of Scope

- Parallel implementation by several Engineers (see Owner Decisions).
- Everything in section 12 of the owner brief, including an ECC migration, background learning, model routing, an evaluation framework, a memory database, a permanent coordinator, mandatory worktrees and additional gates.
- Skills for technologies the owner's applications do not commonly use.
- Reducing the existing Copilot Lead profile below 30,000 characters (E6). It predates this feature and is recommended as separate work.
- Refreshing any application, version bump, push and release, unless separately directed.

## Assumptions

- Agent behaviour is probabilistic and is not exercised live before release; real benefit is measured by SC-006.
- The baseline covers three applications and does not include a React application, so it does not show how specialists perform there.

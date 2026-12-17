---
name: factory-ux-audit
description: Audit the usability of an app or workflow in the running app and return a prioritized improvement backlog, changing nothing. Use only when the owner asks, in any wording, for a usability audit independent of a feature. Do not use as a step in feature delivery, in place of a story's UX review, or on an agent's own initiative.
---

# UX Audit

Find what most hinders intended users across an app or workflow, and give the owner a backlog to choose from.

Also load `factory-ux-review`. Its rules for independence, safe data, the walkthrough, limited reviews, severity, and findings apply here, except where this skill differs. Its verdict, re-review, and story-only rules do not apply.

## Factory Lead: prepare

1. Settle the scope: the whole app, or the workflow the owner named.
2. Identify the intended users and their main goals from existing documents. Ask the owner only what those cannot settle.
3. Note the worktree state, then start the app locally with disposable test data.
4. Assign a fresh UX Designer context. Give it only the scope, the address, each user role, test accounts and data, viewport sizes if known, and tasks stated as user goals. Do not disclose known flaws or hand over documents, design, or source paths. If the owner's request names a suspected problem, keep it out of the assignment and compare it with the results afterwards.

Afterwards, stop the app if you started it. Compare the worktree with the state you noted, since browser tools can save screenshots there, and report any changes the audit left.

If UX Designer is not installed, say so and recommend `specfactory refresh`. Do not present your own reading as an audit.

## UX Designer: audit

Attempt the users' goals in the rendered app first. Add goals that the interface itself suggests within the scope.

Within the scope, cover:

- The way from the entry point through first use, the main tasks, and recurring tasks.
- Correcting and undoing, errors and recovery, and empty states.
- Keyboard use and relevant viewport sizes.
- Consistency between screens in terms, actions, and behavior.

Finish all of this hands-on coverage, including errors, recovery, keyboard, and viewport sizes, before reading any project file. Only then read the approved `.specify/memory/ux-guidelines.md` if present, the constitution, other documents, and source, to compare and to locate causes. Mark anything learned only from reading as not observed in the app.

For a named workflow, cover it and the way into it, not the rest of the app. If the app is too large to cover fully, take the most important goals first. Always state what was and was not covered.

Without browser tools or a running app, follow the limited review rules, but title the report "Limited audit". With no walkthrough possible, you may read the available material directly. If suggesting browser setup, tell the owner to choose and check an exact version, never `latest`.

## Backlog

Write one item per root cause, with all its locations. Keep two lists:

- **Systemic causes**: affect several screens or come from a missing convention.
- **Isolated defects**: everything else, usually confined to one place.

Order each list by severity, then by how often and how many users meet the problem. If that is an estimate, say so. An item takes the severity of its worst effect; preferences and optional improvements are rated Enhancement. Effort is at most a rough note; it never lowers severity or changes the order. Give no numeric scores.

Each item has the finding fields from `factory-ux-review` and a suggested piece of work, small enough to request and check on its own.

## Report

UX Designer returns this to Factory Lead, who presents it in the conversation:

1. The most important problems from both lists, in plain words.
2. Scope, users, tasks as attempted, viewport sizes, tools, and what was not covered.
3. The backlog: every item with the user goal, its location, what was observed (or that it was not observed in the app) and the evidence, why it hinders users, severity, suggested work including the recommended fix, and any guideline breached.
4. What works and should be kept.
5. Unverified items.
6. Recommended guideline changes: rules that are missing, unclear, or themselves cause friction.

Factory Lead may shorten the wording but not drop a field, and may not change a severity without saying so and why.

There is no PASS, FAIL, or LIMITED verdict, and findings do not block any story by themselves. If one affects a story awaiting acceptance, Factory Lead says so and handles it under that story's existing rules.

## Nothing changes

The audit changes no application code, tests, feature documents, or guidelines, and authorizes no fixes. Neither role edits anything for it. Factory Lead saves the backlog only if the owner asks, and only where the owner says.

A fix starts only when the owner asks for it, as ordinary work with the usual approvals. Guideline changes go through `factory-ux-guidelines`, also only when the owner asks.

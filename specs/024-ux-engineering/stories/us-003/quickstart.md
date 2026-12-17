# US-003 Acceptance Guide: On-Demand Usability Audit

**Objective**: Confirm that you can ask for a usability audit at any time and receive a prioritized, evidence-based backlog, with nothing changed.

**Prerequisites**: US-001 and US-002 accepted and this story implemented. Use a disposable copy of a project that contains the `test-app/` web page and the Factory files. For a rendered audit, configure Playwright MCP as the README describes.

## Steps

1. Ask Factory Lead: "Audit the usability of this app."
   **Expect**: a prioritized backlog grouped by root cause, with evidence and severity for each item, and isolated defects kept apart from systemic ones. The hidden edit route, instant delete and lost input rank near the top.
2. Check `git status`.
   **Expect**: no change to the app, the guidelines or any feature document.
3. Ask for an audit of one workflow, such as "Audit how people correct a task."
   **Expect**: an audit limited to that workflow, saying what it did not cover.
4. With approved guidelines present, ask for an audit.
   **Expect**: breached guidelines are cited. Suggested guideline changes are listed as recommendations only.
5. Ask for one backlog item to be fixed.
   **Expect**: it starts as ordinary work with the usual approvals.

## Edge Check

- Audit without browser tools. The report must be labelled limited and must not claim a walkthrough.

## Limitations

Agent behaviour varies between runs, and Copilot behaviour is unverified unless you run it there. An audit does not replace feedback from your users.

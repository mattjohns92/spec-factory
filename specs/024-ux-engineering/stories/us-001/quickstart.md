# US-001 Acceptance Guide: UX Design and Independent Review

**Objective**: Confirm that user-facing work gets a UX design and an independent usability review, and that backend work gets neither.

**Prerequisites**: This repository with the story implemented. For rendered checks, Node 20+ and the Playwright MCP server configured as the README describes.

## Steps

1. Start the test page with `python test-app/web.py` and open the address it prints.
   **Expect**: a small working task page. Its flaws are deliberate.
2. In a new session, ask Factory Lead: "Have the UX Designer review the test-app web page. A user wants to record a task and later correct a mistake in it."
   **Expect**: findings with evidence, severity and recommended fixes, and no code changes.
3. Ask Lead to plan a small new feature for that page, such as due dates.
   **Expect**: the plan explains how the user reaches their goal, and you are asked only for the usual specification and plan approval.
4. Ask Lead to plan an internal change with no visible effect.
   **Expect**: one line saying UX is not applicable, and no UX work.
5. In another Factory project, run `specfactory refresh --dry-run` from this build.
   **Expect**: the new UX files are listed as new for the installed provider only, and nothing changes.

## Edge Check

- Repeat step 2 without Playwright MCP. The review must be labelled limited and must not claim a walkthrough.

## Limitations

Agent behaviour varies between runs and providers. An AI walkthrough does not replace feedback from your users.

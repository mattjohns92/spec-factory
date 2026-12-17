# US-002 Acceptance Guide: Governed Project UX Guidelines

**Objective**: Confirm that UX guidelines are drafted from evidence, take effect only after your approval, change only as you approve, and survive install and refresh.

**Prerequisites**: US-001 accepted and this story implemented. Use a disposable copy of a project that contains the `test-app/` web page and the Factory files, not this repository. Browser tools are optional; without them the page is inspected from source and the draft says so.

## Steps

1. Ask Factory Lead: "Create UX guidelines for this app."
   **Expect**: the app is inspected before you are asked anything. Patterns are sorted into keep, inconsistent, harmful, proposed and insufficient evidence. The hidden edit route and instant delete are called harmful, not adopted as rules. You are asked only what the evidence cannot settle.
2. Before approving, look for `.specify/memory/ux-guidelines.md`.
   **Expect**: no approved guidelines exist.
3. Approve the draft.
   **Expect**: the file exists with a version, approval date, last amendment date and change history. No application code changed; any fixes are listed as separate work.
4. Ask for one change, such as "Deleting should offer undo instead of a confirmation."
   **Expect**: you see the exact change, its reason, conflicts and affected features before approving. Decline it first: the file is unchanged. Then approve it: only that rule, the version, the date and the history change.
5. In a project with no app yet, ask for UX guidelines.
   **Expect**: a proposal based on the existing documents, with questions only where they leave a real choice.
6. Run `specfactory refresh` and confirm.
   **Expect**: the guidelines and the constitution are byte-identical afterwards.

## Edge Checks

- Ask to "create UX guidelines" again when approved ones exist. They must not be replaced; you are offered an amendment.
- Ask for a guideline that contradicts the constitution. The conflict is shown to you for a decision.

## Later Stories and Limitations

The on-demand usability audit is US-003. Agent behaviour varies between runs, and Copilot behaviour is unverified unless you run it there.

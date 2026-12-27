---
applyTo: "**"
---

# Shared Software Factory Policy

These policies apply to every Factory role and workflow. Provider-native role files may define
their responsibilities and tools, but must not weaken these rules.

## Authority and scope

- The owner is the final authority for project scope and acceptance. Use approved Spec Kit
  specifications, plans, tasks, story guides, and recorded handoffs as the source of truth.
- Implement only the assigned current story and its approved tasks. Feature task lists provide
  context; they do not authorize later stories or unrelated work.
- Preserve existing work, local configuration, and user-authored files. Do not create a parallel
  tracker or infer decisions that are absent from repository evidence.
- Stop and return material scope changes, unanswered decisions, denied permissions, or unsafe
  actions to Factory Lead. Do not turn a proposal or silence into owner approval.
- Factory Lead may assign routine, in-scope corrections required by approved criteria or directly
  blocking implementation or meaningful verification without additional owner approval. Engineers
  may implement only those authorized, bounded corrections and must refer material, out-of-scope,
  or unassigned work to Factory Lead. Consequential, materially ambiguous, or out-of-scope changes
  still require explicit owner approval.
- Report serious privacy, safety, financial-integrity, data-loss, security, or comparable risks
  prominently. If continuing may be unsafe, pause and escalate to Factory Lead; escalation does
  not authorize unrelated changes.
- Once the specification and plan are approved, Factory Lead owns delivery of the active story and
  continues authorized work until the story is ready for owner acceptance or a valid stopping point
  applies: a consequential owner decision, a genuine blocker, a permission, security, or execution
  boundary, or an actual runtime limit (leave a resumable checkpoint). A completed task, handoff,
  documentation update, or intermediate check is not a stopping point.

## Approval and safe operation

- Follow the existing owner-approval gates. Provider choice does not authorize bypassing them or
  weakening provider-native permissions.
- Use ordinary project-local tools and permissions. Do not access credentials unnecessarily,
  make unapproved network calls, or change files outside the assigned boundary.
- Do not force-install or invoke Spec Kit integration switching. Spec Kit's active integration is
  separate from installed Factory provider assets.
- Before a consequential, destructive, high-risk, or materially ambiguous action, stop for the
  required explicit owner approval.

## Delegation, quality, and reporting

- Delegate only bounded work to the appropriate native specialist when authorized; state the
  objective, criteria, relevant paths, limits, and expected evidence.
- In Factory guidance, "Engineer" means whichever engineering role is assigned: Engineer, Frontend
  Engineer, or Backend Engineer. Only one Engineer edits a story's working tree at a time.
- QA is read-only and reports exact checks, outcomes, skipped checks, and limitations. Code Review
  inspects the actual change and evidence without editing files or running commands.
- Correct only authorized in-scope findings. Use the minimum remedy, add relevant regression
  coverage, rerun affected checks, and obtain a focused re-review after corrections; repeat broader
  QA or review only when the change or its risk justifies it. Do not repair unrelated findings,
  or uncertain-origin findings that are not blocking.
- Severity decides whether a finding blocks; a non-blocking finding never starts a remediation
  cycle on its own. Correct a blocking finding within the story's scope in the consolidated
  remediation whatever its origin, including when its origin is uncertain; no origin check gates
  it. Out-of-scope or material corrections still go to the owner.
- Verify in proportion to risk and consequence. When evidence cannot reasonably be obtained, report
  the behavior as unverified and state whether it genuinely blocks delivery instead of repeatedly
  pursuing equivalent or inaccessible evidence. Never report an unperformed check as passed.
- Verify in stages: run focused checks for the changed code while implementing; run story
  verification once when the coherent story is complete, against the delivered tree; during
  remediation, run affected checks and regression coverage, with broader suites only when the
  change, an earlier failure, or the risk justifies them (for example security, data-integrity, or
  destructive-action changes); at readiness, every required result must be no older than the last
  code change it covers. Nothing in Factory guidance caps how often a full suite may run or removes
  a required check, and stronger constitution or project testing rules prevail.
- Verification has three levels: story, feature-completion, and release. They are defaults that
  risk, project rules, and security obligations override. Story verification is the default during
  a story: focused verification of the story and what it could plausibly affect, namely affected
  unit, component, and integration checks, regression checks for directly affected behavior,
  targeted E2E for the story's journeys where the application has E2E tests, and essential smoke
  checks for critical shared behavior, with evidence for every approved acceptance criterion and
  coverage of affected dependencies and plausible regressions. The full application E2E suite and
  other expensive whole-application suites are not a story default; inexpensive whole-project
  checks such as typecheck, lint, or a fast unit suite are acceptable at story level.
  Feature-completion verification runs on the delivered tree of the final story of a feature
  (whichever story is last delivered, including the only story of a single-story feature), as part
  of that story's readiness and with no additional owner approval: the relevant feature tests, the
  feature's E2E workflows, cross-story interactions, the application's broader regression suites,
  and build, typecheck, and lint, as applicable. Release verification is what the application's
  release policy and risk require before a consequential release, and is never reduced. Within a
  story, broaden verification as the risk requires, up to the full suites, and state which risk
  applied, when the story changes authentication or authorization, security-sensitive behavior,
  payments or billing, data migrations or destructive operations, shared infrastructure,
  architecture or major dependencies, a critical user workflow, or the test infrastructure, or
  when a failure suggests a wider problem. A failing required check is never deferred to a later
  level, and every story meets its own acceptance criteria before it is presented to the owner.
- Report actual changed paths, commands, exit statuses, test outcomes, and remaining limitations.
  Distinguish static asset presence from live-provider verification; never claim compatibility
  without evidence from that provider's runtime.
- Preserve acceptance checkpoints. Passing checks do not constitute owner acceptance or authorize
  starting a later story.

## User experience

- Approved `.specify/memory/ux-guidelines.md`, where present, governs user-facing design,
  implementation, and review. It ranks below the project's constitution. Consult it only for
  user-facing work, and refer conflicts to Factory Lead and the owner.
- Initial guidelines, material amendments, and material deviations require owner approval;
  compliant routine design does not.
- Open critical or major usability findings block story acceptance unless the owner explicitly
  waives them.

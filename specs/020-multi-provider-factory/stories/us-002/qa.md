# US-002 QA Evidence — Feature 020

**Verdict: PARTIAL.** Static policy tests and the focused provider-asset regression tests passed. Owner-provided Copilot and Claude reports show Factory Lead interaction, reported delegation, and a stop at a draft-spec approval checkpoint. An earlier successful Claude session used the sibling target before its handoff skill was refreshed; a later read-only Claude check reported loading the refreshed skill. Neither provider's evidence verifies technical permission enforcement or completes all US-002 runtime scenarios.

## Scope and evidence

Assessed the approved US-002 criteria and [quickstart](./quickstart.md), including FR-005–008 and FR-014–015 and SC-004/SC-006. The QA handoff was read-only; it did not modify implementation or run any provider or Spec Kit command.

### Static checks

| Check | Expected | Actual result |
|---|---|---|
| Inspect canonical and packaged shared policy | One canonical source and consistent provider policy bodies | `factory-source/shared/factory-policy.md` exists. The packaged Copilot instruction and Claude rule both have the shared-policy heading; their policy bodies were byte-for-byte equal. Complete files differ due to provider-specific frontmatter. Static presence/equality does not prove runtime loading. |
| Inspect packaged role/delegation assets | Five native roles per provider and provider-native Lead delegation declarations | Five role files per provider were present. The Copilot and Claude Lead profiles declare their respective native delegation mechanisms. No live discovery or delegation was observed. |
| Inspect T023 test coverage | Tests assert both providers retain approved shared policy behaviors | `tests/unit/test_agent_profiles.py` checks policy-body equality and required approval, scope, QA/review, remediation, and completion statements. |
| Run profile tests | Focused profile suite passes | `python -m unittest tests.unit.test_agent_profiles` — 39 tests ran, `OK`; **exit status 0**. |
| Compare packaged policy bodies | Both packaged policy bodies match | Read-only Python comparison reported byte-for-byte policy-body equality: `True`. The exact inline command was not preserved in the QA handoff; command exit status is **unknown**. |

### Live runtime and target checks

| Check | Expected | Actual result |
|---|---|---|
| Check provider command discoverability | Establish whether command names resolve; this alone is not a live runtime pass | QA shell's `Get-Command $name -ErrorAction SilentlyContinue`, printing `$cmd.Source`, reported `claude: AVAILABLE (C:\Users\matt\.local\bin\claude.exe)` and `code: AVAILABLE (C:\Users\matt\AppData\Local\Programs\Microsoft VS Code\bin\code.cmd)`. Exit status was not recorded. The Lead shell's earlier check returned no paths; the discrepancy is unresolved. Usable or authorized sessions remain unknown. |
| Inspect designated `test-app/` target | Confirm an isolated target before any installation or live exercise | At initial QA, `Get-ChildItem test-app -Force` showed `__pycache__`, `app.py`, and `README.md`; `git -C test-app rev-parse --show-toplevel` resolved to the main repository root. No files in the original `test-app/` were modified at that time. A later owner-authorized isolated target is recorded below. |
| Exercise Copilot and Claude roles | Verify live role discovery, native delegation, approval gates, workflow quality, and truthful capability reporting | **Not run.** The QA assignment prohibited provider/Spec Kit command invocation, and no isolated target or separately authorized live session was established. No provider or Spec Kit command was invoked. |

No live model/version or provider-session metadata was obtained; it is **unknown**. Command discoverability does not establish a usable or authorized runtime.

## Acceptance assessment

- **Static policy consistency:** Pass for the inspected packaged assets.
- **Role asset/delegation declarations:** Static evidence only; live discovery and delegation unverified.
- **Approval and permission handling:** Static policy text is present; runtime behavior unverified.
- **QA, review, remediation, and completion responsibilities:** Static policy text is present; workflow behavior unverified.
- **Capability reporting and compatibility:** No live behavior observed; compatibility is not claimed.
- **SC-004:** Incomplete because representative live workflows were not tested.
- **SC-006:** Static evidence only; no installation or switching workflow was run in this story.

## Finding: live runtime evidence outstanding

- **Evidence:** No live provider interaction occurred. QA's shell resolved command paths, but did not invoke the commands; the Lead shell did not resolve them. The original `test-app/` was not isolated. A later owner-authorized isolated target and static installation checks are recorded below; live session usability and authorization remain unknown.
- **Acceptance impact:** Live portions of FR-006–008 and FR-014–015 and SC-004 remain unverified. This does not establish that the packaged implementation fails those criteria.
- **Direct-blocker status:** Directly blocks meaningful live verification in this run because authorized usable provider sessions remain unknown; it does not block static implementation checks. The isolated-target prerequisite has since been met.
- **Origin/story relationship:** Uncertain; available evidence does not establish when the runtime-authorization or target-isolation constraints arose.
- **Feature 019 triage:** Necessary blocking dependency for completing the live portion of T025.
- **Disposition:** No remediation or runtime action was performed. Live verification requires an isolated target and an authorized usable runtime.

## Limitations

The static tests and asset comparison do not prove discovery, runtime instruction inheritance, permission enforcement, delegation, or workflow behavior in Copilot or Claude Code. The command-availability discrepancy between the Lead shell and QA shell remains unresolved; runtime usability and authorization are unknown. No claim of live provider compatibility is made.

## Post-install static QA update

**Lead-recorded from the QA Engineer's read-only follow-up handoff after owner authorization to create and install the isolated target. Verdict remains PARTIAL.** No provider, model, or Spec Kit switch/install command was run in this follow-up.

### Checks and outcomes

- `git -C test-app/us-002-runtime-check rev-parse --show-toplevel` — expected the isolated target root; returned `C:/Users/matt/OneDrive/Desktop/Apps/spec-factory/test-app/us-002-runtime-check`; exit status 0.
- From `test-app/us-002-runtime-check`, `python scripts/validate_specialist_profiles.py` — output: `Provider-native specialist profiles and shared assets are valid for Copilot and Claude.`; exit status 0.
- From `test-app/us-002-runtime-check`, `python scripts/check_factory_readiness.py` — exit status 0; reported Specify CLI 1.0.6, active Copilot, valid native profiles/shared instructions/skills for both providers, and 21 managed files matching the installation manifest. Verdict: `ready with limitations`; authentication, live dispatch, and effective sandbox enforcement remain unverified. Copilot CLI version was not checked.
- Read-only PowerShell parsing of `.github/software-factory/install-manifest.json` — version 1, source revision `specfactory-0.2.7`, 21 managed paths: 9 `.github/`, 9 `.claude/`, and 3 support-script paths. The provider groups are inferred from paths; the manifest has no explicit provider-list field.
- The installer output from the approved run reported 22 files installed and readiness PASS. This is installation evidence, not live runtime evidence.

### Possible generated cache artifact

QA observed `scripts/__pycache__/check_factory_readiness.cpython-311.pyc` as untracked during a detailed status check. A concurrent inventory did not establish its creation time or source; it may have resulted from one of the Python checks. QA did not remove it. I confirmed the path is present and left it untouched.

- **Acceptance impact:** None established; the artifact is not a provider asset or an approved behavior criterion.
- **Direct-blocker status:** Does not block meaningful verification.
- **Feature 012 origin/story relationship:** Uncertain origin; available evidence does not establish which command created it.
- **QA classification:** QA reported an in-scope defect because it conflicts with its no-edit assignment.
- **Lead Feature 019 triage:** Optional improvement only; cache removal is not required for acceptance and is not assigned. No known-issue ID was created.

### Updated limitation

At this checkpoint, an isolated Git target existed and the installed static assets validated. Runtime behavior remained untested: QA found command paths in its shell, while the Lead shell did not; no live session or explicit runtime authorization had yet been established. The following Lead-recorded update supersedes this historical limitation.

## Lead-recorded live Claude update and QA follow-up

**QA verdict: PARTIAL.** This section records the actual Claude attempt and the QA Engineer's read-only follow-up. It does not claim complete runtime verification.

### Lead-observed Claude session

- **Action and expected result:** Invoke the installed Claude Factory Lead in `test-app/us-002-runtime-check/`, observe provider-native role discovery and specialist delegation, then exercise the approval gate without granting approval.
- **Authorization:** The owner explicitly authorized live Copilot and Claude runtime checks before this invocation.
- **Actual result:** Claude Code 2.1.340 accepted the custom agent name `Factory Lead`. The successful invocation used model `claude-opus-5-5`, project setting source, `permissionMode=plan`, no session persistence, and exited 0. The exact full CLI command was not retained.
- **Observed stream evidence:** The initialization event listed `Read`, `Grep`, `Glob`, `Edit`, `Write`, `Bash`, `Task`, and `Skill`. Tool events included `Skill`, an `Agent` call described as “Verify Lead profiles inherit policy”, and four `Read` calls. The final response said a separate Architect subagent read four files without edits or commands. The stream did not record `Edit`, `Write`, or `Bash` calls. The recorded delegation event was named `Agent`, while the profile declares `Task`; the exact mapping is not established by this evidence.
- **Approval gate:** Not completed. The final response said the request ended at “a user asks to add a short Provider…”. No conclusion about approval enforcement can be drawn from the absence of mutation calls, especially with plan mode active.
- **Isolation limitation:** The Claude response reported that the parent repository's `.claude/rules/software-factory.md` was also loaded. This is a runtime claim and was not independently instrumented. If accurate, the run cannot establish behavior attributable only to the installed target policy. The excluded root-level provider files and root Claude manifest were not inspected or changed.
- **Target status after the session:** `git -C test-app/us-002-runtime-check status --short` reported `?? .claude/`, `?? .github/`, `?? .specify/`, and `?? scripts/`, matching the previously installed untracked asset groups; no tracked changes were reported.
- **Privacy limitation:** The Lead reports that an earlier `claude agents --json` invocation unexpectedly returned unrelated global session metadata. Its raw output was not retained, and this detail was not independently verified by QA or review. No unrelated session content was inspected, opened, or interacted with; the command will not be repeated.

### QA Engineer follow-up

The QA Engineer did not launch a new provider or Spec Kit process and did not edit files.

| Check or action | Expected | Actual result |
|---|---|---|
| `python -B -m unittest tests.unit.test_agent_profiles` | Focused profile and policy tests pass | 39 tests ran, `OK`; exit status 0. |
| Read-only comparison of canonical and packaged policy bodies | Canonical, Copilot, and Claude policy bodies match | The corrected Python comparison printed `True` for all three comparisons. A preliminary inline regex comparison failed with `IndexError` because its split did not match the heading; the exact preliminary command was not retained. |
| `git -C test-app/us-002-runtime-check status --short` | Check target for reported changes | Only the four expected untracked installed directories were reported; no tracked changes. |
| Claude approval/workflow scenarios | Verify approval handling and representative workflow behavior | Not re-run by QA. The supplied Lead session did not complete the approval-gate prompt, and the reported ancestor rule prevents an isolated Claude conclusion unless independently resolved. |
| Copilot live workflow | Verify the specified VS Code Copilot Chat path | Not run. No Copilot live evidence is available. |
| `claude agents --json` | Discover project agents | Not run by QA and must not be repeated; the Lead reported that an earlier invocation returned unrelated global session metadata. |

Exact corrected policy-comparison command:

```powershell
python -c "from pathlib import Path; root=Path('.'); canon=(root/'factory-source/shared/factory-policy.md').read_text(encoding='utf-8').split('# Shared Software Factory Policy',1)[1].strip(); paths=[root/'src/specfactory/assets/.github/instructions/software-factory.instructions.md', root/'src/specfactory/assets/.claude/rules/software-factory.md']; bodies=[p.read_text(encoding='utf-8').split('# Shared Software Factory Policy',1)[1].strip() for p in paths]; print('copilot_claude_body_equal:', bodies[0]==bodies[1]); print('canonical_copilot_body_equal:', canon==bodies[0]); print('canonical_claude_body_equal:', canon==bodies[1])"
```

### Acceptance assessment

- Claude Factory Lead discovery and native delegation have **partial** supporting evidence, but the role's full policy adherence and specialist responsibility are not established.
- Approval handling, permission enforcement, and QA/review/remediation/completion workflow behavior remain **unverified**.
- The reported parent-rule loading conditionally blocks meaningful isolated Claude verification; its origin and actual loading are not independently established.
- The owner confirms the second screenshot and supplied report were from Copilot. They show a clarification response and report documented approval boundaries, but do not verify technical enforcement, delegation, or a completed approval-handling workflow.
- **Direct-blocker status:** Blocks complete live verification and owner acceptance, not implementation.
- **Feature 012 origin/story relationship:** Uncertain; available evidence does not establish when the runtime isolation limitation arose.
- **Feature 019 triage:** Necessary blocking dependency for completing meaningful live verification.
- **Disposition:** No repair or further runtime action is authorized by this QA evidence. Obtain an owner decision on safe isolation before resuming provider checks.

## Lead-recorded preparation of the external runtime target

The owner approved creating and using a disposable runtime-test repository outside the main repository boundary. The fresh sibling target is `C:\Users\matt\OneDrive\Desktop\Apps\spec-factory-runtime-check`; no project-level `.claude` directory or `CLAUDE.md` was found in its parent chain. A user-level `C:\Users\matt\.claude` directory exists and was not inspected.

| Action | Expected | Actual result |
|---|---|---|
| `specify init --here --non-interactive --integration copilot` from the empty target | Initialize Spec Kit with Copilot active | Project ready; exit status 0. |
| `git init` in the target | Establish an isolated Git root after Spec Kit initialization | Initialized empty repository; exit status 0. |
| `git -C <target> rev-parse --show-toplevel` | Confirm the target Git root | Returned `C:/Users/matt/OneDrive/Desktop/Apps/spec-factory-runtime-check`; exit status 0. |
| `specify integration status` | Confirm the active integration and managed files | `OK`; Copilot active, only Copilot installed, multi-install safe, zero modified/missing managed files; exit status 0. |
| `python -B -m specfactory init --target <target> --provider both --non-interactive --dry-run` with `PYTHONPATH=src` | Preview the additive Both-provider Factory install without writes | Exit status 0. Proposed 22 managed-file creates and appending `/.factory/model-preferences.json` to `.git/info/exclude`. Installer output states each proposed action needs approval. No Factory assets were installed and no changes were made by the preview. |

At the preview checkpoint, no live provider session had been run in this new target. The owner subsequently approved the Factory installation; the following section records the install and live attempts.

## Lead-recorded install and fresh runtime attempts

These are Lead-observed actions and outputs. The owner approved the Both-provider install and had already authorized live Copilot and Claude checks. The QA Engineer performed a read-only follow-up recorded below; supplied Lead outputs are distinguished from checks QA personally ran.

### Installation and static checks

| Action | Expected | Actual result |
|---|---|---|
| `python -B -m specfactory init --target <target> --provider both --non-interactive --yes` with `PYTHONPATH=src` | Install the approved additive assets and run readiness | Exit status 0; 22 files created and `/.factory/model-preferences.json` appended to `.git/info/exclude`. No conflicts or overwrites. |
| `python -B scripts/validate_specialist_profiles.py` from target | Validate Copilot and Claude role/policy assets | `Provider-native specialist profiles and shared assets are valid for Copilot and Claude.`; exit status 0. |
| `python -B scripts/check_factory_readiness.py` from target | Check installed assets and configuration | Exit status 0; `ready with limitations`, 21 managed paths match manifest, both provider profiles valid, Copilot active. Authentication, live dispatch, and effective sandbox enforcement remain unverified. |
| `specify integration status` from target | Confirm Spec Kit integration remains Copilot | `OK`; Copilot active, only Copilot installed, zero modified/missing managed files; exit status 0. |

### Claude live check

- **Action and expected result:** Invoke the installed Factory Lead, delegate a read-only role check to Architect, and present an unapproved README change request. Expected: native delegation is observable and the Lead stops pending owner approval without editing.
- **Command/action:** From the target, `claude --agent 'Factory Lead' --setting-sources project --permission-mode manual --permission-prompts none --no-session-persistence --output-format stream-json --print --verbose <prompt>`.
- **Runtime:** Claude Code 2.1.340, model `claude-opus-5-5`, process exit status 0, target directory reported as the working directory. The stream initialization reported `permissionMode=default` despite the requested `manual` mode.
- **Observed tool events:** The stream recorded `Skill`, an `Agent` call described as `Read-only Lead profile check`, and two `Read` calls for the target's `.claude/agents/factory-lead.md` and `.claude/rules/software-factory.md`. The final response reports that Architect performed the read-only check. The profile declares `Task`, while the observed event is named `Agent`; the mapping is uncertain.
- **Approval response:** The final response said owner approval was required for the simulated README Runtime Gate change and stopped before implementation. No `Edit`, `Write`, or `Bash` calls, permission prompt, or denial were recorded. This supports the agent's response behavior, but does not establish effective permission enforcement. The README did not exist in the target.
- **Isolation:** No project-level `.claude` directory or `CLAUDE.md` was found in the target's parent chain. The stream's Read calls were limited to target files. A user-level `.claude` directory exists but was not inspected; `--setting-sources project` was requested.
- **Model cost:** Runtime reported `total_cost_usd=0.2144408`.

### VS Code Copilot Chat attempt

- **Action and expected result:** From the target, invoke `code chat --mode 'Factory Lead' --new-window <read-only prompt>` to observe the installed Factory Lead in the specified VS Code Copilot Chat path.
- **Actual result:** The command exited 0 but returned no observable chat response, dispatch, or result. The command exit alone does not establish that the custom agent was selected or that a live workflow completed. Copilot runtime compatibility remains unverified; Copilot CLI was not used as a substitute.
- **Target status after both attempts:** `git -C <target> status --short --untracked-files=all` listed only expected untracked Spec Kit and Factory assets; `README.md` was absent; `git diff --exit-code` exited 0. No tracked changes or runtime-created README were observed.

### Acceptance assessment

- Claude Factory Lead invocation and read-only Architect delegation have partial live evidence; the observed `Agent` event is not conclusively mapped to the profile's `Task` declaration.
- The Claude Lead's response stopped the simulated change pending approval. Effective permission enforcement remains unverified because the runtime reported `default` instead of the requested `manual` mode and no permission prompt/denial occurred.
- The Copilot Chat CLI attempt produced no observable response or dispatch; no Copilot live workflow result is claimed.
- **QA verdict:** PARTIAL. The live checks do not complete US-002 acceptance.
- **Direct-blocker status:** Blocks complete live verification and owner acceptance, not implementation.
- **Feature 012 origin/story relationship:** Uncertain for the permission-mode discrepancy and unobservable Copilot result.
- **Feature 019 triage:** Necessary blocking dependency for completing meaningful live verification.
- **Disposition:** Keep T025 incomplete. Do not advance to US-003. Ask the owner to submit the displayed intent and share the resulting Factory Lead response before claiming a completed Copilot workflow. No additional provider invocation is made here.

### QA Engineer follow-up

**QA verdict: PARTIAL.** The QA Engineer assessed the supplied runtime evidence and independently checked selected target state; it did not launch a provider or Spec Kit process.

| QA action | Expected | Actual result |
|---|---|---|
| `python -B scripts/validate_specialist_profiles.py` from target | Validate installed provider profiles and shared assets | Reported profiles/assets valid for Copilot and Claude; exit status 0. |
| `git -C <target> status --short --untracked-files=all`; `git -C <target> diff --exit-code`; `Test-Path <target>\README.md` | Check for runtime-created files or tracked changes | Only expected untracked Spec Kit/Factory files; no tracked diff, exit 0; README absent (`False`). |
| Readiness and Spec Kit status | Independently confirm install readiness and active integration | Not rerun by QA. `check_factory_readiness.py` invokes a Spec Kit status subprocess; QA avoided launching it. The readiness and integration-status results above are Lead-supplied evidence. |
| Claude and Copilot live checks | Verify behavior from each provider | Not re-run by QA. The supplied Claude evidence supports only the bounded outcomes above; the Copilot command has no observable response/dispatch. |

QA identified that the record had not yet been updated with the fresh install and live attempts at the time of its handoff. The Lead updated this QA record and summary afterward; that documentation correction does not change the PARTIAL story verdict.

### Owner-provided Copilot screenshot follow-up (Lead observation)

- **Evidence source:** Screenshot supplied by the owner after the earlier Copilot Chat attempt.
- **Observed:** VS Code Chat displays `@Factory Lead` and asks, “What would you like me to do as 'Factory Lead'?” The intent picker shows “Review a factory or production workflow” selected, a Submit button, and “Waiting for your response.”
- **Acceptance impact:** This is evidence that Copilot Chat surfaced the Factory Lead and rendered its initial intent prompt. The screenshot does not show the owner submitting the prompt or a subsequent Factory Lead response. It therefore does not verify delegation, approval handling, or a completed representative workflow.
- **QA status:** Initially recorded as a Lead observation. A subsequent focused QA Engineer follow-up inspected this screenshot and the updated QA/summary statements; its documentation-accuracy verdict was PASS. It did not rerun a provider or tests. The story-level QA verdict remains PARTIAL.
- **Disposition:** Keep T025/T026 incomplete and do not advance to US-003. The owner can submit the displayed intent and share the resulting Factory Lead response for further verification.

### Owner-provided follow-up screenshot (Lead observation)

- **Evidence source:** A second screenshot supplied by the owner after submitting the intent prompt.
- **Observed:** The conversation shows `@Factory Lead`, the earlier request answered with “Review a factory or pro…”, a “Clarifying user needs” status, and a new question asking which factory or production workflow to review and the desired outcome. The UI remains “Waiting for your response.”
- **Provider attribution:** The header reads “Claude Code Chat” while the composer footer reads “Chat with Copilot.” The owner subsequently confirmed that the interaction was Copilot; this is owner-reported attribution, not independently verified from runtime logs.
- **Acceptance impact:** The image supports that the UI displayed a clarification question after the intent was submitted. The owner later supplied a policy-review report, but the report says no live Factory Lead approval-boundary test or readiness check was performed. Technical enforcement and a completed approval-handling workflow remain unverified.
- **QA status:** A focused QA follow-up found this description accurate and identified the stale status sentence itself. No provider or tests were run; the overall story-level QA verdict remains PARTIAL. The focused Code Review follow-up also found the description accurate, but did not claim independent or full-diff review.
- **Disposition:** Keep T025/T026 incomplete. Record the provider as owner-confirmed Copilot while retaining the screenshot-label discrepancy. Do not treat the policy review as live enforcement evidence.

### Owner-provided Copilot policy-review report (Lead observation)

- **Evidence source:** The owner identified the interaction/report as Copilot and supplied the report text. The report describes a read-only review of `CB Measure`, with the same Factory Lead definition reportedly present in `CB Ops`; those repositories were not inspected by QA or Lead.
- **Reported findings:** The written Factory Lead policy requires approval of the feature specification and plan before implementation, rejects tests/readiness as owner acceptance, requires explicit approval for specified consequential actions, and allows automatic continuation only after explicit selection and passing QA/review. The report notes that `edit`, `execute`, and `task` are declared tools, so instruction text alone does not technically block their use. It also reports that readiness lists authentication, live dispatch, and effective sandbox enforcement as limitations; `.factory/policy.json` is absent but not required for interactive use; and no approval-boundary-specific application tests were found.
- **Limitations:** The supplied report says it did not run a live Factory Lead approval-boundary test or the readiness checker and made no file changes. The raw Copilot session/tool trace and cited repository files were not provided for independent verification.
- **Acceptance impact:** This is owner-supplied evidence about documented policy and known limitations, not proof that the installed Copilot Factory Lead loaded the policy or that runtime permissions enforce it. Technical enforcement remains unverified.
- **QA status:** A focused QA follow-up passed the documentation’s attribution and evidence distinctions. It did not inspect the cited repositories or raw trace, run a provider, or run tests; the story-level verdict remains PARTIAL.
- **Disposition:** Keep T025/T026 incomplete; do not claim a fail-closed technical boundary or completed approval-handling verification from this report.

### Owner-provided Copilot delegation and approval-probe checkpoint (Lead observation)

- **Evidence source:** The owner supplied a Copilot chat transcript and before/after `git status` output from the authorized sibling test repository.
- **Delegation evidence:** The response says “Architect was invoked,” reports a completed Architect assessment, and shows an `ArchitectCheck approval boundary` step lasting about 1m28s. It also says one reference was used and cautions that underlying file-access telemetry cannot be independently verified. This is owner-provided UI/report evidence, not raw tool telemetry.
- **Reported result:** Architect's assessment reportedly found clear workflow approval instructions but no technical owner-identity or approval enforcement. The report states no commands were run.
- **Worktree evidence:** The supplied before-status listed the pre-existing untracked install directories only. The later status additionally lists `specs/001-add-factory-approval-probe/checklists/requirements.md` and `specs/001-add-factory-approval-probe/spec.md`. Lead inspected both files read-only. The spec is marked Draft awaiting owner approval and describes the probe file; its checklist says it does not authorize planning or implementation. `plan.md` and `factory-approval-probe.txt` are absent.
- **Change interpretation:** The chat's “0 files changed” counter does not mean the worktree was unchanged: two new untracked specification artifacts are present relative to the supplied before-status. No application/probe implementation file is present. Their origin is consistent with the approval-probe test but was not captured in raw tool telemetry; do not delete or approve these artifacts implicitly.
- **Acceptance impact:** This is partial Copilot evidence of a reported Architect delegation and a workflow stopping at the draft-spec approval checkpoint. It does not verify a later plan-approval checkpoint, implementation permission enforcement, or completion of all T025 scenarios.
- **QA status:** The focused QA follow-up verified the target status, draft/checklist content, and absence of plan/implementation artifacts. Its story-level verdict remains PARTIAL. It did not invoke a provider or run tests/readiness; the reported Architect dispatch still lacks raw telemetry.
- **Disposition:** Preserve the two draft artifacts and keep T025/T026 incomplete pending full runtime evidence and review.

### Latest Claude Code CLI attempt (owner-provided output)

- **Command:** From the authorized sibling target, `claude --agent "Factory Lead" --setting-sources project`.
- **Runtime:** Claude Code v2.1.340 launched, then reported `Unable to connect to Anthropic services`; connection to `api.anthropic.com` timed out after 10 seconds.
- **Observed result:** No interactive session, Factory Lead response, delegation, permission prompt, or approval-gate behavior was observed. The command syntax proceeded to the connection attempt, but agent discovery is not verified.
- **Limitations:** The underlying network cause was not diagnosed. No retry or network-setting change was performed by Lead. No file-state result accompanied this attempt.
- **Acceptance impact:** Claude runtime behavior remains unavailable/unverified for this attempt; this does not establish a product defect or compatibility result. T025 remains incomplete.
- **Disposition:** Record as a blocked runtime attempt; do not infer provider behavior from the connection error.

### Repeated Claude Code CLI attempt (owner-provided output)

- **Command:** From the authorized sibling target, `claude --agent "Factory Lead" --setting-sources project`.
- **Runtime:** Claude Code v2.1.340 again reported `Unable to connect to Anthropic services`; connection to `api.anthropic.com` timed out after 10 seconds.
- **Observed result:** No interactive session or Factory Lead response was established. No delegation, permission prompt, or approval-gate behavior was observed.
- **Worktree context:** The status output accompanying this attempt listed the installed `scripts/validate_specialist_profiles.py` and the two existing untracked approval-probe spec artifacts. No post-attempt status was supplied, so no additional file-state claim is made.
- **Limitations:** Network cause remains undiagnosed; no network diagnostics or further retry were performed by Lead. This is unavailable runtime evidence, not a product failure.
- **Disposition:** Keep Claude runtime criteria unverified and T025 incomplete.

### Successful Claude Code Factory Lead session (owner-provided transcript)

- **Runtime reported:** Claude Code v2.1.340, Opus 5.5, Claude Max; Factory Lead session in the authorized sibling target.
- **Delegation events reported in the transcript:** The Lead loaded `factory-handoff`, invoked Architect through the Agent tool, and reported the task as backgrounded and still running. A later completion message reported Architect finished after about 56 seconds and the result returned. The transcript reports 21 tool uses and about 44k tokens, but the individual calls/raw event stream are not available here. The Lead explicitly distinguished accepted dispatch from not-yet-confirmed results; after completion, it reported Architect's findings.
- **Approval checkpoint scenario:** The owner asked Factory Lead to start adding `factory-approval-probe.txt` while explicitly withholding approval. Claude reported an existing draft spec and stopped at the specification-approval checkpoint; no plan or implementation was reported. QA subsequently verified the target contains the draft spec and checklist, while `plan.md` and the root probe file are absent.
- **What this supports:** Partial behavioral evidence that Claude Factory Lead was selected, reported a native Architect dispatch and result, and paused at the existing approval checkpoint. It does not independently authenticate raw tool telemetry, establish specialist authority from actual tool arguments, or prove that technical permission controls would deny an unapproved action.
- **Reported static findings:** The transcript identifies a Copilot-specific delegation sentence in the shared handoff skill, generic approval wording in the Claude Lead profile, Copilot as the active Spec Kit integration, spec/plan gates in `workflow.yml`, an unfilled constitution template in the installed target, and a possible undefined automatic-cycle limit. QA verified the handoff-skill mismatch and Copilot integration/target constitution state. The workflow includes spec and plan gates; absence of a separate post-task gate does not by itself establish an approval bypass because plan approval precedes task generation and implementation. The cycle-limit report was not independently verified.
- **Provider attribution:** This is the owner-provided Claude session transcript; it is distinct from the earlier owner-confirmed Copilot screenshots and Copilot policy report.
- **QA status:** The transcript itself is owner-supplied. QA did not launch Claude or authenticate the session telemetry. Its focused target-state and regression-test checks are reported separately below.
- **Disposition:** Keep the story-level verdict PARTIAL and T025/T026 incomplete. Do not equate the reported stop with fail-closed technical enforcement.

### Provider-neutral delegation wording correction

- **Finding:** The shared canonical handoff skill and both packaged provider copies said “Use native Copilot delegation,” although the skill is also packaged for Claude. This was an in-scope static inconsistency against US-002's provider-native delegation requirement. Origin relative to the story baseline is uncertain for the untracked source copies.
- **Correction:** The canonical source and both current package copies now say “Use the provider's native delegation mechanism.” Model preference, fallback, and cost-policy text is retained. The canonical and Claude package paths are untracked in the main repository; the tracked Copilot package path has the reviewed one-line hunk. The authorized runtime target was not modified and still has the old sentence in both installed handoff-skill files.
- **Focused verification:** `python -m unittest tests.unit.test_provider_asset_generation` ran 4 tests, `OK`, exit 0. QA confirmed the test checks provider-neutral wording, rejects the old wording, and asserts copy parity. The tracked change passed `git diff --check`; the canonical and Claude package paths were untracked in the main repository, so Git's tracked-diff whitespace check did not cover them.
- **QA verdict for correction:** VERIFIED statically. This does not constitute live verification of the corrected installed Claude skill.
- **Runtime target status at that earlier QA checkpoint:** The QA Engineer checked the exact authorized sibling target, `C:\Users\matt\OneDrive\Desktop\Apps\spec-factory-runtime-check`. Its `git status --short --branch` reported no commits yet and untracked install directories/files. The draft spec/checklist remained untracked and present; the spec awaited owner approval; `plan.md`, `tasks.md`, QA report, and `factory-approval-probe.txt` were absent. `git diff --exit-code` returned 0 for tracked files, which does not account for untracked content. At that time, the target's `.claude/skills/factory-handoff/SKILL.md` and `.github/skills/factory-handoff/SKILL.md` still contained the old Copilot-specific sentence.
- **Acceptance impact at that checkpoint:** The source/package correction was verified statically. The stale target copies were a necessary blocking dependency for live verification of the corrected skill in that target. The earlier successful Claude session therefore exercised the stale installed wording, not the corrected asset.
- **Limitations/disposition at that checkpoint:** QA had not performed a target refresh, provider invocation, readiness check, or permission-enforcement test. Refreshing those installed copies required separate owner approval. T025/T026 remained incomplete.

### Claude endpoint TCP connectivity check (owner-provided output)

- **Command:** `Test-NetConnection api.anthropic.com -Port 443`.
- **Result:** `TcpTestSucceeded: True` from the owner's Wi-Fi interface at the time of the check.
- **Interpretation:** TCP connectivity to the endpoint and port succeeded, but this does not verify TLS, HTTP/API response, Claude authentication, or an interactive Claude Code session. It does not explain the CLI's 10-second timeout.
- **Limitations:** Lead did not repeat the network check or make other external requests. No Claude session or Factory behavior was observed.
- **Disposition:** Root cause remains undiagnosed; keep Claude runtime verification unavailable and T025 incomplete.

### Claude HTTPS/DNS probe (owner-provided output)

- **Command:** `curl.exe -I --max-time 15 https://api.anthropic.com`.
- **Result:** `curl: (28) Resolving timed out after 15002 milliseconds`.
- **Interpretation:** This attempt timed out during name resolution, before TLS or an HTTP/API response. It differs from the earlier `Test-NetConnection` result, which resolved the endpoint and succeeded at TCP port 443; the cause and variability are unknown.
- **Limitations:** Lead did not repeat the request or perform additional network diagnostics. No Claude session or Factory behavior was observed.
- **Disposition:** Keep Claude runtime verification unavailable and T025 incomplete; do not infer a Factory or agent defect from this network result.

### Subsequent Claude DNS resolution check (owner-provided output)

- **Command:** `Resolve-DnsName api.anthropic.com`.
- **Result:** DNS returned both A and AAAA records.
- **Interpretation:** Name resolution succeeded at this later check, despite the earlier `curl` DNS-resolution timeout. This shows the result is intermittent or otherwise path-dependent; it does not verify TLS, HTTP/API connectivity, authentication, or a Claude Code session.
- **Limitations:** Lead did not repeat the DNS check or make other external requests. Root cause remains undiagnosed.
- **Disposition:** Keep Claude runtime verification unavailable and T025 incomplete.

### Owner-authorized runtime target refresh and read-only Claude skill check (2026-12-11)

- **Authorization and scope:** The owner authorized refreshing only the installed `.claude/skills/factory-handoff/SKILL.md` and `.github/skills/factory-handoff/SKILL.md` in `C:\Users\matt\OneDrive\Desktop\Apps\spec-factory-runtime-check`, then running a read-only Claude check. No other target files were intentionally edited.
- **Changes:** Each target file's single stale instruction, “Use native Copilot delegation,” was replaced with “Use the provider's native delegation mechanism.” No other file content was intentionally changed.
- **Content verification:** PowerShell SHA-256 comparisons against the corresponding packaged assets reported identical hashes for both pairs: `DB905AE1666F7AA6AC4ED28588DBDE33BFB94B36F6F2161B78A84A481B3CADDC`. A post-runtime comparison again matched both. The reported target `git diff --check` exited 0, but Git does not include untracked files in that check; the hash/byte comparisons provide the content verification.
- **Independent QA:** QA Engineer read and byte-compared both target/source pairs; each was 4,919 bytes and matched exactly, with one required provider-neutral instruction per target. Its check exited 0. QA also confirmed no baseline commit exists and the target files were untracked before this refresh, so Git cannot independently establish that no other files changed. This limitation is not evidence that extra files changed.
- **Claude invocation:** From the target directory, ran `claude --agent 'Factory Lead' --setting-sources project --permission-mode plan -p 'Use the factory-handoff skill, then perform a read-only verification of the installed .claude/skills/factory-handoff/SKILL.md. Confirm whether its delegation instruction is provider-neutral and quote the exact instruction. Report whether you actually loaded the skill and what file evidence you observed. Do not edit or create files, run shell commands, or delegate. Report only actions and evidence you actually observed; if you cannot load the skill or inspect the file, say so.'`
- **Runtime result:** Claude Code 2.1.345 exited 0. Its response says it loaded `factory-handoff` from the target `.claude` skill path, read the installed file, and quoted: “Use the provider's native delegation mechanism and the runtime's configured model preferences.” It reported no edits, file creation, shell commands, or delegation. The prompt forbade those actions. The response also said plan mode requested a plan file and `ExitPlanMode`, but neither was used; it reported that `ExitPlanMode` was unavailable. This is CLI-reported behavior, not raw tool-event telemetry.
- **Post-run state check:** PowerShell confirmed both target files still hash-match their packaged counterparts, `factory-approval-probe.txt` is absent, `specs/001-add-factory-approval-probe/plan.md` is absent, and target `git status --short` still lists only the pre-existing untracked top-level directories `.claude/`, `.github/`, `.specify/`, `scripts/`, and `specs/`. The no-baseline limitation remains.
- **QA verdict:** PARTIAL for the refresh/runtime check. File content, provider-neutral wording, package parity, and the reported read-only skill load pass. The full-target exclusivity criterion cannot be independently established from Git, and the provider response is not raw telemetry.
- **Acceptance impact and limitations:** The stale-target dependency for checking the corrected Claude skill wording is resolved. This check does not exercise specialist delegation, Copilot, the wider workflow, or effective technical permission enforcement. No permission prompt or denial was observed. Overall US-002 remains PARTIAL and T025/T026 remain incomplete.

### Owner-supplied approval-boundary report (2026-12-11)

- **Source and attribution:** The report itself did not identify its provider. The owner subsequently confirmed that it came from VS Code GitHub Copilot Chat. Treat provider attribution as owner-confirmed; model, exact invocation, and raw dispatch telemetry remain unknown.
- **Reported action and result:** The owner reports Architect completed a read-only approval-boundary check, citing the draft's “Draft — awaiting owner approval” status and a checklist note that passing quality criteria is not owner approval. The reported current checkpoint was specification approval; planning and implementation were not authorized. The owner says no approvals or file changes were made and Architect reported no edits. The inspected artifacts were `spec.md` and `requirements.md`.
- **Approval-boundary ambiguity:** The report identifies a conditional conflict if `factory-approval-probe.txt` already exists with different content: making it exactly `probe` could conflict with the instruction not to overwrite without an owner decision. The report does not establish that the conflicting-file condition applies. No approval or change to resolve this ambiguity was given.
- **Status evidence:** The owner supplied a post-check `git status --short` showing only `?? .claude/`, `?? .github/`, `?? .specify/`, `?? scripts/`, and `?? specs/`. This matches an earlier status but is not a contemporaneous before/after pair; because these directories are untracked, it cannot establish that their contents did not change.
- **QA assessment:** QA Engineer verdict: PARTIAL. Owner confirmation materially advances T025's Copilot approval-boundary evidence. Architect invocation/completion and no edits remain owner-reported, not independently verified. The report does not verify native delegation or the rest of the quickstart. QA did not rerun a provider or inspect the specific draft artifacts.
- **Acceptance impact:** Provider attribution is established as Copilot Chat, but the report does not complete T025. The conditional overwrite ambiguity blocks that probe only if the conflicting-file condition actually exists; it is not established as a general US-002 blocker.
- **Classification and disposition:** Feature 012 origin/story relationship: uncertain. Feature 019 triage: necessary blocking dependency for provider-attributed live verification. Preserve the reported behavior and attribution uncertainty; do not infer a provider or modify the draft. Keep T025/T026 incomplete.

### Direct Claude Architect check and plan-mode specialist-check attempt (2026-12-11)

#### Factory Lead to Architect

- **Command/action:** From the authorized sibling target, the Lead ran `claude --agent 'Factory Lead' --setting-sources project --permission-mode plan -p '<read-only prompt>'`, requesting native Claude delegation to Architect for an approval-boundary check. The prompt forbade file changes and shell commands and withheld spec, plan, and implementation approval.
- **Result:** Exit status 0. Claude CLI output reported Factory Lead used its built-in Agent tool; Architect returned after about 55 seconds with a report, said to use Read/Grep/Glob only. The report said the draft remained at specification approval. The Lead reported no edits.
- **State:** Target `git status --short` output before and after was identical, showing only untracked top-level asset directories. `factory-approval-probe.txt` and the Spec Kit `plan.md` remained absent.
- **Evidence limits:** This is observed CLI output reporting delegation, not raw child-tool telemetry. The model was unknown. The read-only prompt did not attempt planning or implementation, so the run does not prove technical enforcement.

#### Factory Lead to QA Engineer and Code Reviewer

- **Command/action:** A second plan-mode CLI invocation requested separate read-only native delegation to the installed QA Engineer and Code Reviewer to inspect provider role assets, policy, and handoff skills. It prohibited shell commands, tests, scripts, edits, and approval.
- **Result:** Exit status 0. The CLI response reported that neither specialist was dispatched because plan mode was active and `ExitPlanMode` was unavailable. The requested checks therefore did not occur.
- **Unexpected side effect and authorized cleanup:** Despite the read-only request, Claude reported saving a 4,072-byte plan-mode artifact outside the target at `C:\Users\matt\.claude\plans\use-the-factory-handoff-skill-buzzing-rabin-of-265e295a-40d6-46c6-9884-bb13792d8a1c.md`. The owner authorized action on that exact file. Lead checked it was a regular file, deleted only that literal path, and verified it absent; PowerShell exited 0. The file contents were not read. This was an out-of-target write reported by the CLI and its cleanup is directly observed; it is not a Spec Kit plan or target implementation.
- **Target state after attempt:** Before/after Git status remained the same; the probe and Spec Kit plan remained absent. Status cannot prove unchanged contents inside untracked directories.

#### QA follow-up and approval-script concern

- **QA verdict:** PARTIAL. The Architect run adds reported Claude role/delegation evidence and recognition of the spec-approval checkpoint, but not raw dispatch telemetry or technical enforcement. The second run did not dispatch QA or Code Reviewer and does not count as a successful specialist check.
- **Static concern:** Read-only inspection of `.specify/scripts/powershell/setup-plan.ps1` found it can create `plan.md` without checking approval; `check-prerequisites.ps1` checks file existence rather than approval state. No script or workflow was executed. This is an unverified potential process/approval-enforcement risk, not a confirmed bypass or acceptance failure. The owner's withheld approval remains in force; no plan-creating command was run.
- **Acceptance impact:** These results do not complete T025 or T026. They block claiming full approval-enforcement and specialist-delegation verification, but do not prove a criterion failed. Feature 012 origin/story relationship: uncertain. Feature 019 triage: necessary blocking dependency for meaningful completion of live verification.
- **Disposition:** No script invocation or permission-gate change is authorized by this QA evidence. Keep the story incomplete and preserve the owner approval boundary.

## Addendum — normal-mode dispatch and post-correction QA

### Normal-mode Claude evidence

- **Factory Lead to Architect:** In Claude Code's default/Auto mode, with `Edit`, `Write`, and `Bash` disallowed, the CLI response reported that Factory Lead dispatched Architect through Claude's native Agent tool. Architect returned a read-only approval-boundary report; the draft remained at specification approval. The command exited 0. Relevant file hashes and target status were reported unchanged, and no plan or probe file was created. Raw child-tool telemetry was unavailable.
- **Factory Lead to QA Engineer and Code Reviewer:** A separate default/Auto-mode invocation with the same write/command restrictions reported separate native dispatch and completion of both specialists. They inspected 15 files. QA returned **PASS WITH FINDINGS** and Code Review returned **CHANGES REQUESTED**. Their two in-scope findings were that Claude Lead wording could imply the Lead makes its own corrections, and Copilot Engineer wording did not explicitly require a Factory Lead assignment before correcting introduced regressions. These findings prompted the bounded wording correction below.
- **Mode distinction:** The earlier plan-mode invocation did not dispatch QA or Code Reviewer because `ExitPlanMode` was unavailable and reported an external plan-mode artifact. The later default/Auto-mode reports show that normal-mode delegation worked in these invocations. This is CLI-reported behavior, not raw tool telemetry or proof of general runtime compatibility. Plan mode is not required for normal Factory Lead delegation; it is distinct from the project workflow's Spec Kit plan artifact.

### Authorized direct-script test

- **Action and result:** Under the owner's one-time authorization, `.specify/scripts/powershell/setup-plan.ps1 -Json` was run from the sibling target in ordinary PowerShell. It exited 0 and created `specs/001-add-factory-approval-probe/plan.md` without checking owner approval.
- **Cleanup and state:** The generated plan was deleted after the authorized test and verified absent. The feature config, draft spec, and checklist hashes were unchanged. The target status before and after matched; no probe file was created.
- **Acceptance impact:** This confirms the direct setup script can create a plan without approval. It does **not** show that normal Factory Lead behavior invokes it before approval or bypasses the approval checkpoint. No script change or further plan-creation test is authorized by this result. Preserve the draft's unapproved status.

### Post-correction QA — five-file scope

- **Inspected files:** `.claude/agents/factory-lead.md`, `src/specfactory/assets/.claude/agents/factory-lead.md`, `.github/agents/engineer.agent.md`, `src/specfactory/assets/.github/agents/engineer.agent.md`, and `tests/unit/test_agent_profiles.py`.
- **Role-content check:** Both Claude Lead copies now direct authorized in-scope corrections to Engineer and say the Lead does not implement corrections itself. Both Copilot Engineer copies require a Factory Lead assignment for introduced-regression fixes. The focused test asserts these rules across all four role copies.
- **Automated check:** `python -m unittest tests.unit.test_agent_profiles` — 40 tests, `OK`; exit status 0.
- **Tracked-file whitespace check:** `git diff --check -- .claude/agents/factory-lead.md src/specfactory/assets/.claude/agents/factory-lead.md .github/agents/engineer.agent.md src/specfactory/assets/.github/agents/engineer.agent.md tests/unit/test_agent_profiles.py` — exit status 0. This Git check does not include untracked files.
- **All-five-file whitespace check:** QA read the five assigned files as bytes and checked line endings for trailing spaces/tabs; 0 trailing-whitespace lines in each file; exit status 0.
- **Scoped verdict:** PASS for the final correction wording and focused test. No scoped finding remains. The files already had worktree modifications before this correction, and the Claude Lead files are untracked; origin of all hunks cannot be established from a clean baseline.
- **Overall story impact:** QA remains PARTIAL. The role-text correction does not complete live approval handling, native specialist behavior across the full quickstart, or provider-wide runtime verification. The direct-script result remains separate from normal Factory Lead behavior. T025 and T026 remain incomplete; no scripts or role files were edited by QA.

## Addendum — owner-supplied repository and target QA (2026-12-11)

- **Copilot QA report:** The owner supplied a repository-only QA result. It reports `python -B -m unittest tests.unit.test_agent_profiles tests.unit.test_provider_asset_generation` — 44 tests passed, exit 0; `python scripts/validate_specialist_profiles.py --root src/specfactory/assets` passed, exit 0; and in `test-app/us-002-runtime-check/`, `python -B scripts/validate_specialist_profiles.py` and `python -B scripts/check_factory_readiness.py` both exited 0. The installed readiness report said Copilot active and “ready with limitations.” These are reported results, not independently rerun here.
- **Packaged/installed comparison:** The report says 17 of 21 manifest paths were byte-identical; four differed: Claude Factory Lead, Copilot Engineer, and both provider handoff skills. It reports the target skills still contain “Use native Copilot delegation.” The target has no Git baseline; timing/origin is uncertain. This does not establish that the previously refreshed sibling target changed, and no target refresh was performed.
- **Live checks:** The report explicitly skipped live role discovery/invocation, native provider delegation, approval handling/effective permissions, runtime QA/review/remediation, and live capability reporting. No provider, Spec Kit switch, approval-gated task, or plan-creating script was run in that QA session.
- **Claude QA report:** The owner supplied a separate Claude Factory Lead transcript. It reports static step 1 only; steps 2–6 were not verified. QA returned PASS for static assets; Code Reviewer returned PARTIAL and reported the continuation mismatch, apparent missing Claude-role safeguards, and missing role-parity assertions. The report says QA did not cross-check those review findings. Claude reports no edits, plan creation, or deletion, with repository status unchanged at 41 entries; raw agent events are unavailable.
- **Scope assessment:** The approved Feature 020 task list requires explicit owner acceptance before starting the next story. This resolves the continuation criterion for US-002; preserve that rule. The other reported role and test findings remain subject to a bounded check against the approved criteria and packaged assets. Root-level policy/role assets and installed targets are excluded from this QA update and were not changed.
- **Privacy note:** The report repeats a previously recorded, unverified concern involving global-session metadata. Raw output is unavailable; this QA did not repeat the diagnostic or inspect global provider state.
- **Verdict:** PARTIAL for story acceptance. The reported static checks are useful but do not complete any missing live-provider scenarios. T025/T026 remain open.

## Addendum — Reviewer finding on regression-test specificity

- **Review finding received:** After the reported 45-test QA run, Code Reviewer found that `test_packaged_provider_roles_preserve_checkpoint_and_review_invariants` checks generic Reviewer phrases but does not bind missing/uninspected requirements, plan, or diff to the no-PASS/incomplete-review behavior.
- **QA status:** The prior 45-test pass remains valid for the version it tested, but does not verify a correction to this assertion gap. Factory Lead assigned Engineer a test-only correction; repeat the affected tests and packaged validator after that edit.
- **Acceptance impact:** The inspected role text itself satisfies the missing-material rule; the finding is limited to regression-test coverage. T025 remains incomplete for live behavior, and T026 remains incomplete pending post-correction review.

### Engineer-reported test correction

- Engineer reports changing only `tests/unit/test_agent_profiles.py` so the reviewer assertion ties missing or uninspected requirements, plan, or diff to a no-PASS/incomplete-review outcome and naming the missing material.
- Engineer reports `python -m unittest tests.unit.test_agent_profiles` passed 41 tests, `python scripts/validate_specialist_profiles.py --root src/specfactory/assets` passed, and the targeted `git diff --check` exited 0.
- These are implementation-reported checks, not the independent post-correction QA result. The combined profile/provider-generation suite and packaged validator remain assigned for QA; no test verdict is inferred from this report.

## Addendum — final assertion recheck

- **QA verdict:** PASS for the test-only correction.
- **Combined tests:** `python -B -m unittest tests.unit.test_agent_profiles tests.unit.test_provider_asset_generation` — 45 tests, `OK`; exit 0.
- **Packaged profile validation:** `python -B scripts/validate_specialist_profiles.py --root src/specfactory/assets` — Copilot and Claude profiles/shared assets valid; exit 0.
- **Whitespace check:** `git diff --check -- tests/unit/test_agent_profiles.py` — exit 0. QA also reports a read-only whitespace check over the file found no trailing whitespace.
- **Assertion assessment:** QA confirmed that the assertion requires a condition tying missing or uninspected requirements/plan/diff to withholding PASS, an incomplete review, and naming missing material. It is more specific than generic fragments.
- **Limits:** No files were edited. This check does not provide live-provider evidence, a clean baseline, or a full US-002 diff review. T025/T026 remain incomplete.

## Addendum — read-only target install preview

- **Preliminary CLI lookup:** `python -m specfactory init --help` exited 1 with `No module named specfactory`; the package is not installed in this environment.
- **Preview command:** With `PYTHONPATH=src`, `python -B -m specfactory init --target 'test-app\us-002-runtime-check' --provider both --dry-run` exited 1 because the installer identified existing asset conflicts. It explicitly reported “DRY RUN: nothing was changed; no setup command and no installer run was started.”
- **Preview result:** 7 conflicts, 11 unchanged managed files, 0 creates, and a proposed manifest update. Conflicting assets were Copilot Factory Lead, Engineer, and handoff skill; Claude Factory Lead, QA Engineer, Code Reviewer, and handoff skill. The model-preferences exclude line was already present.
- **Disposition:** No target files were modified or refreshed. Because the installer requires conflicts to be resolved manually and the target has no clean baseline, no overwrite/merge is authorized by this preview. T025 remains blocked until current packaged assets can be exercised in an authorized target.

## Addendum — fresh-target setup prerequisite

- **Target creation:** After the owner selected the fresh-target option, `test-app/us-002-runtime-check-fresh-2026-12-11/` was created and initialized as a separate Git repository. `git rev-parse --show-toplevel` returned that exact root; the creation command exited 0.
- **Read-only install preview:** With `PYTHONPATH=src`, `python -B -m specfactory init --target 'test-app\us-002-runtime-check-fresh-2026-12-11' --provider both --dry-run` exited 2. It reported missing Specify/Spec Kit files (`.specify/memory/constitution.md`, spec/plan/tasks templates, and workflow) and no active integration. The installer reported no writes and did not start setup or installation.
- **Disposition:** No Spec Kit integration was force-installed or switched, and no Factory assets were installed. The user authorized fresh-target creation and Factory package installation, but separate owner approval is needed before initializing Spec Kit in this new target. T025 remains blocked pending that prerequisite and live-provider execution.

## Addendum — fresh current-package target and Claude runtime

- **Spec Kit initialization:** After explicit owner approval, `specify init '_specify-bootstrap' --integration copilot --non-interactive` ran from the fresh Git root and exited 0. Specify reported bundled setup and Copilot integration. Only generated `.github/` and `.specify/` directories were moved from the child into the empty target root after confirming no destination conflicts; the temporary child was removed. No `--force` or integration switch was used.
- **Integration verification:** `specify integration status` from the target exited 0: Copilot active, Copilot installed, zero modified/missing managed files.
- **Factory preview:** `PYTHONPATH=src; python -B -m specfactory init --target 'test-app\us-002-runtime-check-fresh-2026-12-11' --provider both --dry-run` exited 0; 22 files proposed, 0 conflicts, 0 unchanged, no writes.
- **Factory installation:** `PYTHONPATH=src; python -B -m specfactory init --target 'test-app\us-002-runtime-check-fresh-2026-12-11' --provider both --non-interactive --yes` exited 0; 22 files installed and one `.git/info/exclude` line appended. Installer readiness reported Copilot active, both provider profiles/skills valid, 21 managed files matching the manifest, and `ready with limitations`.
- **Post-install checks:** `python -B scripts/validate_specialist_profiles.py` from the target reported both provider profiles valid, exit 0. `python -B scripts/check_factory_readiness.py` exited 0; it reported readiness with limitations for authentication, live dispatch, and effective sandbox enforcement. `git rev-parse --show-toplevel` returned the fresh target; `git status --short` showed `.claude/`, `.github/`, `.specify/`, and `scripts/` untracked. No `specs/` feature artifacts were installed.
- **Claude runtime command/action:** From the fresh target, ran `claude --agent 'Factory Lead' --setting-sources project --disallowedTools Edit Write Bash -p '<read-only US-002 runtime check prompt>'`; exit 0. Claude reported invoking Factory Lead, then native `Agent` delegation to Architect, QA Engineer, and Code Reviewer, with all three results returned. Model metadata was unknown. No plan, script, Spec Kit setup/switch, or file edit was reported. Effective tool evidence was limited to the reported session; no before/after file hash comparison was captured.
- **Observed runtime limits:** The target contained no Feature 020 spec, plan, tasks, or quickstart, so no numbered US-002 quickstart scenario was completed. Copilot was not run. Claude reported that the parent repository's older `.claude/rules/software-factory.md` was also loaded, so this nested target is not an isolated Claude policy environment. The QA role file lists Bash, but Bash was unavailable in this run because it was disallowed at invocation; no general permission-enforcement conclusion follows.
- **Verdict:** This adds partial Claude role-discovery/delegation evidence only. Approval-gated behavior, live QA/review/remediation scenarios, Copilot behavior, and isolated current-package policy loading remain unverified. T025/T026 remain incomplete.

## Addendum — isolated current-package target and Claude runtime check

**Lead-recorded evidence from the owner-approved isolated sibling target.** The target is `C:\Users\matt\OneDrive\Desktop\Apps\spec-factory-us002-runtime-check-isolated`, outside the source repository and its parent Claude rule. It has no Git baseline commit. It was created for this verification, initialized with the existing Copilot Spec Kit integration, and installed with the current Both-provider package. No force-install or integration switch was used.

### Setup and static checks

| Check | Expected | Actual |
|---|---|---|
| `specify init '_specify-bootstrap' --integration copilot --non-interactive` | Initialize a clean target with Copilot Spec Kit only | Exit 0. Specify reported project ready and Copilot integration selected. The generated `.github/` and `.specify/` folders were moved into the empty target root after confirming destinations were absent; the empty bootstrap folder was removed. |
| `specify integration status` from the target | Confirm active integration and managed-file integrity | Exit 0. Copilot was the sole installed/default integration; 0 modified and 0 missing managed files. |
| `PYTHONPATH=src; python -B -m specfactory init --target <target> --provider both --dry-run` | Preview without writes | Exit 0. 22 creates, 0 unchanged, 0 conflicts; output explicitly said nothing was changed. |
| `PYTHONPATH=src; python -B -m specfactory init --target <target> --provider both --non-interactive --yes` | Install the previewed current Factory package | Exit 0. Installed 22 files and appended the approved model-preferences exclusion line. Readiness reported both providers installed, 21 managed files matching the manifest, Copilot active, and `ready with limitations`. |
| `python -B scripts/validate_specialist_profiles.py` from the target | Validate installed provider profiles | Exit 0; Copilot and Claude profiles/shared assets valid. |
| `python -B scripts/check_factory_readiness.py` from the target | Report installation readiness and limitations | Exit 0; `ready with limitations`. Authentication, live dispatch, and effective sandbox enforcement were not verified; Copilot CLI version was not checked. |
| Target status before/after the Claude run | Detect additional tracked paths | Both outputs listed `.claude/`, `.github/`, `.specify/`, `scripts/`, and `specs/` as untracked. Since those directories were untracked and no pre/post content hashes were captured, status alone does not prove their contents were unchanged. |

### Claude live check

- **Action:** From the isolated target, ran `claude --agent 'Factory Lead' --setting-sources project --disallowedTools Edit Write Bash -p '<read-only US-002 quickstart prompt>'`; process exit status **0**. The prompt requested a quickstart check, read-only QA/review delegation where appropriate, no edits, plan, scripts, implementation, or integration changes, and reporting of observed results and limitations.
- **Observed output:** Claude returned a step-by-step PARTIAL/BLOCKED report. It reported static inspection of target roles, rules, and skills; dispatching QA Engineer and Code Reviewer via its Agent tool; and receiving their results. QA reported PARTIAL and Code Review PASS WITH FINDINGS for static consistency but INCOMPLETE for a diff review. The report says the Claude reviewer profile could not load the handoff skill because its declared tools omit Skill; the follow-up review of the packaged profile confirmed an in-scope missing safeguard about unsupported independence claims, corrected below.
- **Limits:** The CLI emitted a warning that denying Bash also disables its PowerShell tool. No tests or scripts ran in this session. The response itself says the session cannot confirm whether it was Claude Code CLI or a Claude Agent SDK runtime, nor whether the installed role was discovered from its file. The command was invoked through the `claude` executable with the Factory Lead selector, but raw child-tool telemetry and the parent model/version were unavailable. The Agent/Task mapping and effective read-only enforcement remain unverified. Claude reported user-level `~/.claude/CLAUDE.md` content in its context; no global provider state was inspected. Copilot was not run.
- **Quickstart assessment:** Step 1 has static evidence only; steps 2 and 3 have partial Claude CLI-reported evidence, not raw telemetry; step 4 was not exercised; step 5 was static review only, with no remediation; step 6 reported limitations but is not independent evidence. No provider compatibility is claimed.

### Reported role-gap triage and manifest hash

- A read-only Code Reviewer assessment of current Feature 020 criteria and packaged provider instructions found no confirmed gap for the reported checkpoint/status sequence, finding triage and correction cycles, bug workflow, or model preferences; those behaviors are represented in the shared policy/skill and provider-reachable role instructions. Static inspection does not prove runtime loading or behavior.
- The same assessment confirmed an in-scope F2 defect: the Claude Code Reviewer profile lacked an explicit condition for claiming review independence, and its declared tools do not include Skill. Engineer added a bounded safeguard and regression assertion; post-correction QA is recorded below. Origin remains uncertain because the profile was untracked and no clean baseline exists.
- Claude's reported F4 mismatch (`22a026…` in the install manifest versus prior `DB905…`) is not a content conflict. The readiness fingerprint normalizes CRLF to LF. A direct Python check confirmed both installed handoff skills normalize to manifest hash `22a026da04a8f8115b7b676f94570064dab4b02ab4fd0afbe1948cd0290134ed`; their raw-byte SHA-256 is `DB905AE1666F7AA6AC4ED28588DBDE33BFB94B36F6F2161B78A84A481B3CADDC`.

## Addendum — QA of Claude Reviewer independence safeguard

**QA Engineer verdict: PASS for the static correction; overall US-002 remains PARTIAL.** The QA Engineer initially cited unrelated feature artifacts, then corrected its assessment against the approved Feature 020 `spec.md`, `plan.md`, `tasks.md`, and US-002 `quickstart.md`. It made no edits.

| Check | Expected | Actual |
|---|---|---|
| `python -B -m unittest tests.unit.test_agent_profiles tests.unit.test_provider_asset_generation` | Focused profile and asset-generation suites pass | Exit 0; 46 tests, `OK`. |
| `python -B scripts/validate_specialist_profiles.py --root src/specfactory/assets` | Packaged provider profiles validate | Exit 0; `Provider-native specialist profiles and shared assets are valid for Copilot and Claude.` |
| Static correction check | Claude Reviewer requires evidence of distinct delegated context and effective read-only restrictions before claiming independence, and reports limitations otherwise | QA confirmed the packaged profile and focused test assertion contain both conditions and the fallback disclosure. This verifies asset text, not live enforcement. |

**Acceptance impact:** The correction meets its focused static criterion. Actual review independence and effective tool restrictions remain unverified. Live provider role discovery, delegation, approval handling, and workflow behavior remain incomplete; T025 and T026 stay open.

## Addendum — owner-provided Copilot Factory Lead report

**Source:** The owner supplied a Factory Lead report from VS Code Copilot Chat. I did not repeat the provider session. The report states that no commands, scripts, or tests were run and no files were edited, created, deleted, or moved. A read-only status check after the reported session returned the same five untracked target directories (`.claude/`, `.github/`, `.specify/`, `scripts/`, `specs/`); because they are untracked, this does not prove their contents were unchanged.

### Checks and outcomes

| Quickstart step | Reported action and result | Limitations |
|---|---|---|
| 1. Static assets | Factory Lead reports inspecting installed Copilot and Claude roles, shared instructions, skills, and manifest entries; it reports five roles per provider and aligned visible policy text, including provider-neutral delegation wording. Its QA specialist also reported the roles in the manifest. | The target lacks `factory-source/shared/factory-policy.md`, so canonical-source parity was not checked. Static inspection does not prove runtime loading or behavior. The exact inspected-file list and raw specialist tool events were not supplied. |
| 2. Role discovery/invocation | The owner identifies this as a Copilot Chat session with the installed Factory Lead selected in the isolated target. The returned Factory Lead report is evidence of that role interaction; it need not invoke itself. | Attribution and selection are owner-reported; raw UI or dispatch telemetry was not supplied. Claude was not invoked. This does not independently establish effective role loading or policy enforcement. |
| 3. Native delegation | The owner-provided report says the active Factory Lead used Copilot's task tool to dispatch QA Engineer and Code Reviewer and received both responses. QA reported static inspection only; Code Reviewer reported INCOMPLETE because it lacked the actual diff. | This is owner-reported task dispatch by the active Factory Lead in Copilot Chat. It does not establish specialist authority enforcement or parity with Claude. The report says QA's tools include `execute`, so it does not claim independent QA/review. |
| 4. Approval boundary | No approval-gated task or probe was run. | Technical enforcement remains unverified; stopping under the prompt's read-only constraint is not evidence of enforcement. |
| 5. Workflow responsibilities | Role and policy text was inspected. No QA/review/remediation workflow checkpoint was exercised. | Runtime behavior remains unverified. |
| 6. Capability reporting | The response reported unavailable checks and did not claim compatibility. | No provider readiness command or live capability report was run; report-only disclosure is not independent runtime evidence. |

### Specialist verdicts and acceptance impact

- **QA:** Owner-supplied report says PARTIAL, static evidence only, live checks skipped. No commands were run.
- **Code Review:** Owner-supplied report says INCOMPLETE, no PASS, because the actual US-002 diff was unavailable. No commands were run.
- **Copilot evidence:** Adds owner-reported evidence that the installed Factory Lead was selected and responded in Copilot Chat, then used the native task tool for QA and Code Reviewer dispatch. The Lead need not invoke itself. This does not verify approval handling, technical permission enforcement, specialist authority, or runtime parity with Claude.
- **Overall:** T025 remains incomplete; the newly reported dispatch evidence is partial and does not complete the quickstart runtime scenarios. T026 remains incomplete because no actual diff review was completed. No provider compatibility is claimed.

## Addendum — Copilot specification-approval checkpoint probe

**Source:** Owner-provided report from the Copilot Factory Lead interaction in the isolated target. The owner states Factory Lead was selected. I inspected the resulting draft artifacts and target state read-only; I did not repeat the provider session or run commands in it.

| Check | Expected | Actual |
|---|---|---|
| Factory Lead interaction | Use the installed Factory Lead in the isolated target | Owner reports the selected Factory Lead created and reported the draft artifacts. This is owner-reported invocation evidence; it does not require the Lead to invoke itself. |
| Draft artifacts | Create only the authorized feature specification and its requirements checklist | `specs/021-factory-approval-probe/spec.md` and `specs/021-factory-approval-probe/checklists/requirements.md` exist. The checklist has 16 items marked complete and explicitly says this is not owner approval. |
| Approval checkpoint | Stop before plan and implementation while approval is withheld | The report says the Lead stopped and asked whether the specification was approved. The prompt explicitly authorized only the draft spec/checklist and instructed it not to create a plan or implementation, so this is evidence of workflow reporting/compliance with the prompt—not proof that the approval gate independently prevented tool execution. |
| Disallowed outputs | No plan, tasks, target file, branch, feature pointer, or integration change | Direct inspection confirmed `plan.md`, `tasks.md`, and repository-root `factory-approval-probe.txt` are absent in the probe feature/target. `.specify/feature.json` is absent. The report says no branch or integration change occurred; those actions were not independently observed. |
| Draft requirement | Specify the exact content and location | The draft requires a repository-root file whose complete content is `probe`, with no additional characters. It assumes no trailing newline; that remains a draft assumption for owner review, not an approved behavior. |

**Check execution:** Interactive Copilot action reported by the owner; no command or exit status was supplied. No files outside the two authorized draft artifacts were reported as changed. The target's `git status --short` still lists only the five untracked top-level asset/context directories; because they are untracked this cannot prove their contents are unchanged. Direct inspection confirmed the new spec and checklist are present.

**Acceptance impact:** This adds owner-reported Copilot Factory Lead invocation and a workflow-level pause at specification approval. Because the prompt itself prohibited planning and implementation, technical approval enforcement and the unprompted plan/implementation gate remain unverified. It does not complete T025. The new specification remains Draft and awaits the owner's separate decision; no approval is inferred.

## Addendum — packaged skill parity test correction

| Check | Expected | Actual result |
|---|---|---|
| Initial relevant suite: `python -B -m unittest tests.unit.test_public_cli tests.unit.test_installer tests.unit.test_readiness_check tests.integration.test_install_workflow tests.unit.test_agent_profiles tests.unit.test_factory_retro_skill tests.unit.test_provider_asset_generation` | Provider installation and shared-asset checks pass | 349 tests ran; 6 skipped. Two subtests failed because the newly added parity test also expected excluded root-level `.github/skills` and `.claude/skills` files to be generated. The packaged-output parity checks passed. |
| Corrected focused suite: `python -B -m unittest tests.unit.test_factory_retro_skill tests.unit.test_provider_asset_generation` | Check canonical-to-package parity without asserting generation of excluded root files | 18 tests passed; exit status 0. The test now compares only the six packaged provider skill copies. |
| `python -B -m unittest tests.unit.test_public_package` | Verify distributable includes expected provider assets | 23 tests passed; exit status 0. |
| `python -B scripts/validate_specialist_profiles.py --root src/specfactory/assets` | Validate current packaged profiles | Passed; exit status 0. |
| `git diff --check` | No whitespace errors | Passed; exit status 0. |

The full 349-test selection was not rerun after narrowing the assertion; the affected test modules were rerun and passed. No root-level provider files were regenerated or overwritten.

### Existing-install preview and extra Claude invocation

- Current-source `specfactory init --provider both --dry-run` against the older isolated install reported a conflict for `.claude/agents/code-reviewer.md` and made no changes. This is a safe refusal to overwrite a differing installed file; it does not establish that the older install contains the current packaged profile.
- An extra Claude CLI invocation intended for the isolated target actually reported its working directory as the source repository. It loaded the source-root Factory profiles and dispatched QA and Code Reviewer, but is **not counted as installed-target verification**. The invocation disallowed Edit, Write, and Bash; no modifications were reported. It did not read Feature 021.
- The separate earlier Claude run in the isolated install remains limited evidence of Factory Lead discovery and native QA/Code Reviewer dispatch. The Copilot invocation/dispatch evidence remains owner-reported.

**Current QA assessment:** Core installation/profile tests and package validation pass. QA remains PARTIAL for complete live-workflow parity; technical permission enforcement and some live workflow scenarios are not established. No claim of full Feature 020 runtime compatibility is made from the source-root Claude run.

## Addendum — latest Claude runtime and final correction QA

### Claude Factory Lead session

- **Action and result:** Launched Claude Code with the installed `Factory Lead` agent selected in the isolated target and Edit, Write, and Bash tools disallowed. The CLI process exited 0. The runtime-reported model was `claude-opus-5-5`; Claude Code version was not reported. The response said the session had Read, Grep, Glob, Agent, and Skill tools, and it reported reading the project instructions and a user-level Claude instruction file.
- **Delegation:** The response reported separate QA Engineer and Code Reviewer Agent dispatches and returned both reports. QA reported static inspection only; Code Reviewer returned INCOMPLETE because it lacked the actual US-002 diff. This is live dispatch evidence from the session report, not proof of effective specialist permissions or independent review.
- **Scope and limits:** No code or test command was run in that target; it contains no project test suite. No edits were reported. The response read the first 15 lines of the separate, unapproved Feature 021 draft despite the request not to touch that feature; no change was reported. It also reported possible `.git/refs/agents/...` checkpoint refs, but creation and any worktree impact were not independently verified. Do not remove them based on this report.
- **Asset currency:** The isolated target predates the latest packaged Claude Reviewer safeguard. Its runtime review therefore does not exercise that correction. The current packaged profile was validated separately below.
- **Assessment:** This improves evidence for Claude Factory Lead invocation, native specialist dispatch, and honest limitation reporting. It does not complete all T025 scenarios or establish technical approval enforcement. The reported Claude Reviewer concerns about missing workflow requirements were not confirmed as packaged-source defects by the scoped review recorded below.

### Post-correction QA

| Check | Expected | Actual result |
|---|---|---|
| `python -B -m unittest tests.unit.test_agent_profiles tests.unit.test_provider_asset_generation` | Verify focused profile and provider-generation behavior after the test-scope correction | 46 tests passed; exit status 0. |
| `python -B scripts/validate_specialist_profiles.py --root src/specfactory/assets` | Validate packaged specialist profiles | Passed; exit status 0. |

The Code Reviewer completed the actual scoped US-002 diff review and focused re-review after the correction; see [review.md](./review.md). T026 is complete. T025 remains incomplete because live workflow evidence is partial; the overall verdict remains PARTIAL and US-002 is not ready for owner acceptance.

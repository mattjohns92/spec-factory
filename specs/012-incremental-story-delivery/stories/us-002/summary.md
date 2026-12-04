# F012 US2 checkpoint summary

## Status

**Accepted by owner; progression to F012 US3 authorized.** On 2026-12-04 the owner said, “Let's move on to US3 then,” accepting this checkpoint and authorizing the next F012 story. This does not accept or authorize F015 US3.

The owner directed use of the in-repository test app. The F012 US2 test-target exception is recorded in the spec, plan, task and story guide. Broader feature-level disposable integration remains separate under T029.

## Scope and implementation

- The current bounded target was F015 US2 only, dependent on its accepted US1 baseline.
- Lead directly observed the actual native Engineer task-tool dispatch and returned result. The complete bounded assignment and result are preserved in [qa.md](qa.md). Engineer found acceptance met and made no app changes.
- The dispatched task IDs were F015 US2 T010/T011, not F012 US3 T010/T011. No F012 or F015 US3 work was started.
- The declined `--format` idea remains excluded. No new material scope request or genuinely large change arose; neither scenario was manufactured.
- The app, tests and README were already untracked. Fingerprints matched before and after the current handoff, establishing no changes during it but not a historical implementation delta.

## Verification

| Action | Result |
|---|---|
| F015 US2 positional-input guide probe | One name at EOF and spaced input with stdin open passed; exact output preserved and no wait observed |
| Blank/empty and multiple-argument probes | All rejected without task output or prompting |
| Controlled-stdin zero-argument checks | Prompt, fresh-process behavior, validation and EOF behavior passed |
| `python -B -m unittest tests.unit.test_test_app` | 8 passed, `OK`, exit 0 (previously reported; not rerun in latest QA reassessment) |
| `python -B -m unittest tests.unit.test_test_app tests.unit.test_story_delivery_profiles` | 25 passed, `OK`, exit 0 (rerun by latest QA reassessment) |
| SHA-256 fingerprints of app, test and README | Matched pre-dispatch baseline |
| `git --no-pager diff --check` | Exit 0; untracked files are not included |
| QA Engineer | **VERIFIED** for F012 T009 bounded-handoff exercise |
| Code Reviewer | **PASS** for substantive T009 readiness; report synchronized here |

QA used controlled stdin rather than a separate terminal-interactive session. It also checked the no-wait behavior with stdin held open. The Code Reviewer did not rerun tests or independently observe the dispatch.

## Authentication and evidence

The successful native dispatch and return in the active Copilot task runtime establish operational capability for this workflow. QA and Code Reviewer assessed the retained assignment/result and Lead's observation; neither claims to have personally witnessed that call. Separate account identity/authentication telemetry was unavailable and is not needed as an independent product outcome. No authentication identity, task ID, or actual runtime model is claimed.

The earlier QA BLOCKED and reviewer PARTIAL verdicts were based on the retained handoff being incomplete. They are superseded by the full preserved assignment/result, latest QA VERIFIED reassessment, and final review.

## Remaining work and limitations

- No material scope-pause request or genuinely large change arose; both live scenarios remain unverified. The guide says not to manufacture work.
- The app/test/README paths were untracked; no historical baseline-to-final diff is available. Current fingerprints show no changes during this handoff.
- **T029 remains open** for broader feature-level disposable integration; it is separate and does not block this T009 checkpoint.
- The F012 US2 checkpoint was accepted and progression to F012 US3 was authorized as recorded above. The owner accepted the F015 US2 checkpoint on 2026-12-04 at 14:42 (+10:30). The T029 replay remains limited to F015 US2; F015 US3 remains unstarted and outside its scope.

### Relevant paths

- F012 scope and test-target alignment: `spec.md`, `plan.md`, `tasks.md`, and `stories/us-002/quickstart.md`.
- F012 evidence: `stories/us-002/qa.md`, `review.md`, and this `summary.md`.
- F015 app paths unchanged during this handoff: `test-app/app.py`, `tests/unit/test_test_app.py`, and `test-app/README.md`.

**Factory Lead report writer:** Factory Lead<br>
**Factory Lead model:** unknown

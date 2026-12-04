# Research: Simple Test App

## Decisions

- **Use the repository's Python runtime and standard library.** The existing project already requires Python 3.11+ and uses `unittest`; a new framework or dependency would not help this small app.
- **Keep the app in its own folder.** This makes it easy to identify and change the test target without treating it as part of the published package. An external seed or generated copy was rejected by the owner for this purpose.
- **Keep data only for the current interaction.** The owner explicitly chose no persistence and one task-name input/display flow. A database, task list, and completion tracking are outside the initial scope.
- **Inventory before removing old Feature 014 material.** The plan records prior approval to remove fixture guidance from shared files. Preserve current shared behavior and do not infer deletions from that approval alone.

## Feature 014 Inventory

- No `specs/014-*` directory or tracked path specifically identifying Feature 014 is present in the current checkout.
- The prior constitution version contained an external acceptance-fixture requirement. The current draft has already removed it; the owner has now directed that live Spec Factory workflow tests use `test-app/`.
- The current Lead and Engineer profiles and their packaged copies do not contain the old external-fixture instruction, and the current worktree diffs do not remove it. Preserve their current contents.
- Disposable-workspace guidance in the roadmap and older feature artifacts belongs to those distinct features, not Feature 014. No deletion or amendment to those files is proposed as part of this inventory.
- No additional Feature 014-specific deletion is identified. Do not remove unrelated records, shared code, configuration, or historical feature guidance.

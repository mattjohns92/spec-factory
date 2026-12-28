# Owner Setup and Release: US-003 Install by name

## Part 1: One-time setup (about 10 minutes, only you can do this)

### PyPI

1. Create an account at <https://pypi.org/account/register/> and confirm your email address.
2. Turn on two-factor authentication under Account settings, and store the recovery codes safely.
3. Open <https://pypi.org/manage/account/publishing/>. Under "Add a new pending publisher", choose GitHub and enter:

   | Field | Value |
   | --- | --- |
   | PyPI Project Name | `specfactory` |
   | Owner | `mattjohns92` |
   | Repository name | `spec-factory` |
   | Workflow name | `publish.yml` |
   | Environment name | `pypi` |

This does not reserve the name. Someone else could still register `specfactory` before the first release. If that happens, publishing fails and we choose another name.

### GitHub

1. In the `spec-factory` repository, open Settings, then Environments, then New environment. Name it `pypi`.
2. Tick "Required reviewers", add yourself, and save. Leave "Prevent self-review" off, or you cannot approve your own release.
3. Under "Deployment branches and tags", choose "Selected branches and tags" and add the branch `main`.

Do not create any PyPI token or GitHub secret.

## Part 2: Release v0.10.0 (each step needs your approval)

1. Commit the accepted story, build the release files, verify them and record their hashes.
2. Push the branch and open a pull request. Check that <https://pypi.org/project/specfactory/> still says "not found", then merge to `main`.
3. Create the `v0.10.0` tag and GitHub release with the verified files.
4. In GitHub, open Actions, then "Publish to PyPI", then "Run workflow". Keep `main`, enter `v0.10.0`, and run it.
5. When it pauses, compare the two hashes in the run summary with `RELEASING.md`, then approve the `pypi` deployment.
6. Check a clean install by name.

Do steps 2 to 5 in one sitting. Once merged, the public README tells people to install `specfactory` by name, so the name should be yours by then. If someone else takes it first, we change the README back immediately.

## Try the release check now

This checks the real v0.9.0 release without publishing anything. In PowerShell, from the Spec Factory folder:

```powershell
$t = "C:\temp\sf-release"; mkdir $t | Out-Null
gh release download v0.9.0 --repo mattjohns92/spec-factory --dir "$t\dist"
python scripts/check_release.py --tag v0.9.0 --dist "$t\dist"
```

Expect it to refuse: this folder is now version 0.10.0, so the v0.9.0 files do not match it.

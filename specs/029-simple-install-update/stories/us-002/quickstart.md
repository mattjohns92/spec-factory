# Try It: US-002 `specfactory update`

Spec Factory is not on PyPI yet, so this uses a local folder as the package source and a pretend version 99.0.0. Everything goes in `C:\temp\sf-update`; your own tools are not touched. Use one PowerShell window, in the Spec Factory folder.

## 1. Install the current version from a local source

```powershell
$t = "C:\temp\sf-update"; mkdir "$t\source" | Out-Null
$env:UV_TOOL_DIR = "$t\tools"; $env:UV_TOOL_BIN_DIR = "$t\bin"; $env:UV_CACHE_DIR = "$t\cache"
uv build --wheel --out-dir "$t\source"
$env:UV_FIND_LINKS = "$t\source"; $env:UV_NO_INDEX = "1"
uv tool install specfactory
```

## 2. Create a project with it

```powershell
mkdir "$t\shop" | Out-Null; git init "$t\shop"
& "$t\bin\specfactory.exe" init --target "$t\shop" --provider claude
Add-Content "$t\shop\.claude\agents\engineer.md" "My own rule"
```

## 3. Pretend a new version was released, then update

```powershell
python -c "import pathlib; from tests.integration.test_update_workflow import make_version; s = pathlib.Path(r'C:\temp\sf-update\source'); make_version(next(s.glob('*.whl')), '99.0.0', s)"
cd "$t\shop"
& "$t\bin\specfactory.exe" update --dry-run
& "$t\bin\specfactory.exe" update
& "$t\bin\specfactory.exe" update
```

Expect: the dry run shows full differences. The first update asks once, updates the command to 99.0.0, updates `architect.md` and keeps your edited `engineer.md`. The second says there is nothing to update.

Close the window afterwards; the settings above last only for that window. You can then delete `C:\temp\sf-update`.

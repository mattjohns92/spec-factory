# Test app

This tiny command-line app is a target for trying Spec Factory changes directly in this repository.

From the repository root, run:

```powershell
python test-app\app.py
```

Enter a task name and the app displays it. Tasks are not saved.

To supply a task name without a prompt or reading stdin, pass it as one
positional argument:

```powershell
python test-app\app.py "Write a test"
```

The app displays the name unchanged, including leading and trailing spaces.
An empty or whitespace-only argument, or two or more arguments, produces an
error without a prompt or any task output.

Pass `--uppercase` to display a valid task name in uppercase. The flag works
with a positional task or with the existing prompt:

```powershell
python test-app\app.py --uppercase "Write a test"
python test-app\app.py --uppercase
```

Pass `--numbered` to prefix the displayed task with `1. `. The numbering flag
also works with the prompt and can be combined with `--uppercase` in either
order:

```powershell
python test-app\app.py --numbered "Write a test"
python test-app\app.py --numbered --uppercase "Write a test"
python test-app\app.py --uppercase --numbered
```

## Web page

`web.py` serves a small task page with the Python standard library:

```powershell
python test-app\web.py
```

Open the address it prints. Pass `--port` to choose another port, and press
Ctrl+C to stop. The page listens only on this computer (`127.0.0.1`). Tasks are
kept in memory and return to the sample tasks when you restart it.

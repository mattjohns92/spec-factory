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

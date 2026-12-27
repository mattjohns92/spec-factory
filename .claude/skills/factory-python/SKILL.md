---
name: factory-python
description: Python guidance on structure, typing, errors, resources, concurrency and testing. Use when writing or changing Python code. Do not use when Python only runs the project's tooling and is not being changed.
---

# Python

Follow the project's supported Python version, layout, formatter and dependency tool. Prefer the
standard library when it does the job, and do not add a dependency without approval.

## Structure

- Keep reading, writing and network calls at the edges, and put decisions in plain functions that can
  be tested without them.
- Give modules no side effects on import. Put script behavior behind `if __name__ == "__main__":`.
- Pass configuration in rather than reading globals or the environment deep in the code.
- Use a dataclass for structured data instead of loose dictionaries or long tuples.

## Correctness

- Never use a mutable default argument; use `None` and create it inside.
- Use `is None` when zero, an empty string or an empty list is a valid value.
- Add type hints to public functions, following the project's checker. Hints do not validate input, so
  check external data where it enters.
- Use `Decimal` or integer units for money, and timezone-aware datetimes.
- Do not change a collection while iterating over it. Remember that a generator is used up after one
  pass.
- A closure created in a loop sees the variable's last value; bind it explicitly.

## Errors and resources

- Catch the specific exception you can handle, around the smallest block. Never use a bare `except` or
  silently pass.
- Add context and keep the cause with `raise ... from error`.
- Use `with` for files, locks and connections.
- Give every network call and subprocess a timeout.
- Log with the `logging` module in long-running programs, without secrets.

## Files and processes

- Use `pathlib`, and always give `encoding="utf-8"` for text. Windows defaults differ.
- Write important files to a temporary file in the same directory, then replace the original.
- Pass subprocess arguments as a list without `shell=True`, and check the return code.
- Do not use `pickle`, `eval` or unsafe YAML loading on untrusted data.

## Concurrency

- Use `asyncio` for many waiting operations, threads for blocking calls and processes for CPU work.
- Do not call blocking code inside a coroutine. Keep a reference to created tasks and await them so
  failures are seen.
- Protect shared state, and make cancellation and shutdown leave data consistent.

## Tests

Use the project's test runner and run the affected module or test by name. Test behavior at the edges:
empty, boundary, malformed and failing dependency. Use temporary directories, replace the clock,
network and randomness, and patch a name where it is used rather than where it is defined.

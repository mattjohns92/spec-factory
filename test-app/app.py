import sys


def main():
    args = sys.argv[1:]
    uppercase = "--uppercase" in args
    numbered = "--numbered" in args
    task_args = [arg for arg in args if arg not in ("--uppercase", "--numbered")]

    if len(task_args) > 1:
        print("Only one task-name argument is allowed.", file=sys.stderr)
        return 1

    if task_args:
        task = task_args[0]
    else:
        try:
            task = input("Enter a task: ")
        except EOFError:
            print("No task was provided.", file=sys.stderr)
            return 1

    if not task.strip():
        print("Task cannot be empty.", file=sys.stderr)
        return 1

    if uppercase:
        task = task.upper()

    prefix = "1. " if numbered else ""
    print(f"{prefix}Task: {task}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

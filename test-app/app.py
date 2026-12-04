import sys


def main():
    if len(sys.argv) > 2:
        print("Only one task-name argument is allowed.", file=sys.stderr)
        return 1

    if len(sys.argv) == 2:
        task = sys.argv[1]
    else:
        try:
            task = input("Enter a task: ")
        except EOFError:
            print("No task was provided.", file=sys.stderr)
            return 1

    if not task.strip():
        print("Task cannot be empty.", file=sys.stderr)
        return 1

    print(f"Task: {task}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

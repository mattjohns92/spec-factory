import subprocess
import sys
import unittest
from pathlib import Path


APP = Path(__file__).resolve().parents[2] / "test-app" / "app.py"


class TestAppTests(unittest.TestCase):
    def run_app(self, input_text, *args):
        return subprocess.run(
            [sys.executable, "-B", str(APP), *args],
            input=input_text,
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
        )

    def test_displays_entered_task(self):
        result = self.run_app("Write a test\n")

        self.assertEqual(result.returncode, 0)
        self.assertIn("Write a test", result.stdout)

    def test_displays_entered_task_with_surrounding_spaces(self):
        result = self.run_app("  Write a test  \n")

        self.assertEqual(result.returncode, 0)
        self.assertRegex(result.stdout, r"(?m)Task:   Write a test {2}$")

    def test_empty_input_is_an_error(self):
        result = self.run_app("   \n")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("task", result.stderr.lower())

    def test_end_of_input_is_an_error(self):
        result = self.run_app("")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("task", result.stderr.lower())

    def test_previous_task_is_not_restored(self):
        first = self.run_app("First task\n")
        second = self.run_app("Second task\n")

        self.assertEqual(first.returncode, 0)
        self.assertEqual(second.returncode, 0)
        self.assertNotIn("First task", second.stdout)
        self.assertIn("Second task", second.stdout)

    def test_displays_one_positional_task_unchanged_without_waiting_for_stdin(self):
        task = "  Write a test  "
        with subprocess.Popen(
            [sys.executable, "-B", str(APP), task],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        ) as child:
            try:
                # Keep stdin open without sending input until the app exits.
                child.wait(timeout=10)
            except subprocess.TimeoutExpired:
                child.kill()
                stdout, stderr = child.communicate()
                self.fail(f"App did not exit with stdin open: {stdout=!r}, {stderr=!r}")
            stdout, stderr = child.communicate()

        self.assertEqual(stdout, f"Task: {task}\n")
        self.assertEqual(stderr, "")
        self.assertEqual(child.returncode, 0)

    def test_rejects_blank_positional_task_without_prompting(self):
        for task in ("   ", ""):
            with self.subTest(task=task):
                result = self.run_app("", task)

                self.assertEqual(result.stdout, "")
                self.assertNotIn("Enter a task:", result.stderr)
                self.assertIn("Task cannot be empty.", result.stderr)
                self.assertNotEqual(result.returncode, 0)

    def test_rejects_multiple_positional_tasks_without_prompting_or_partial_output(self):
        for args in (
            ("First task", "Second task"),
            ("First task", "Second task", "Third task"),
        ):
            with self.subTest(args=args):
                result = self.run_app("", *args)

                self.assertEqual(result.stdout, "")
                self.assertNotIn("Enter a task:", result.stderr)
                self.assertRegex(
                    result.stderr.lower(),
                    r"\b(?:too many|multiple|(?:only|exactly|at most) (?:one|1)|single)\b",
                )
                self.assertNotEqual(result.returncode, 0)

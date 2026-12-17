"""Functional checks for the local task page."""

import http.client
import importlib.util
import io
import subprocess
import sys
import threading
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from urllib.parse import urlencode


WEB = Path(__file__).resolve().parents[2] / "test-app" / "web.py"


def load_web():
    spec = importlib.util.spec_from_file_location("test_app_web", WEB)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


web = load_web()


class WebPageTests(unittest.TestCase):
    def setUp(self):
        self.server = web.TaskServer(0)
        self.addCleanup(self.server.server_close)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.shutdown)

    def request(self, method, path, fields=None, headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=10)
        self.addCleanup(connection.close)
        body = None if fields is None else urlencode(fields)
        connection.request(method, path, body, headers or {})
        response = connection.getresponse()
        return response.status, response.getheader("Location"), response.read().decode("utf-8")

    def test_listens_only_on_the_local_address(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")

    def test_lists_and_shows_sample_tasks(self):
        status, _, text = self.request("GET", "/")
        self.assertEqual(status, 200)
        for title, _, _ in web.SAMPLE_TASKS:
            self.assertIn(title, text)
        status, _, text = self.request("GET", "/tasks/1")
        self.assertEqual(status, 200)
        self.assertIn("Two boxes of A4", text)

    def test_adds_a_task(self):
        self.assertEqual(self.request("GET", "/new")[0], 200)
        self.assertEqual(self.request("GET", "/new/form?type=standard")[0], 200)
        fields = {"title": "Caf\u00e9 order", "notes": "One\r\nTwo"}
        self.assertEqual(self.request("POST", "/new/form", fields)[:2], (303, "/"))
        self.assertIn("Caf\u00e9 order", self.request("GET", "/")[2])
        self.assertIn("One\nTwo", self.request("GET", "/tasks/4")[2])

    def test_changes_a_task(self):
        self.assertIn('href="/entities/2"', self.request("GET", "/entities")[2])
        self.assertIn('value="Book meeting room"', self.request("GET", "/entities/2")[2])
        fields = {"title": "Book large room", "notes": ""}
        self.assertEqual(self.request("POST", "/entities/2", fields)[0], 303)
        self.assertIn("Book large room", self.request("GET", "/tasks/2")[2])

    def test_marks_a_task_done_and_not_done(self):
        for expected in (True, False):
            self.assertEqual(self.request("POST", "/tasks/1/done", {})[:2], (303, "/tasks/1"))
            self.assertIs(self.server.tasks[1]["done"], expected)

    def test_deletes_a_task(self):
        self.assertEqual(self.request("POST", "/tasks/1/delete", {})[:2], (303, "/"))
        self.assertNotIn("Order printer paper", self.request("GET", "/")[2])
        self.assertEqual(self.request("GET", "/tasks/1")[0], 404)

    def test_rejects_invalid_input_without_changing_tasks(self):
        before = {number: dict(task) for number, task in self.server.tasks.items()}
        for path in ("/new/form", "/entities/1"):
            for fields in ({"title": "  "}, {}, {"title": "x" * 41}, {"title": "ok", "notes": "x" * 501}):
                with self.subTest(path=path, fields=fields):
                    status, _, text = self.request("POST", path, fields)
                    self.assertEqual(status, 400)
                    self.assertIn('role="alert"', text)
        self.assertEqual(self.server.tasks, before)

    def test_escapes_entered_text_everywhere(self):
        hostile = '"><script>x</script>'
        self.request("POST", "/new/form", {"title": hostile, "notes": "</textarea>" + hostile})
        for path in ("/", "/tasks/4", "/entities/4"):
            with self.subTest(path=path):
                text = self.request("GET", path)[2]
                self.assertIn("&quot;&gt;&lt;script&gt;", text)
                self.assertNotIn("<script>", text)
        self.assertEqual(self.request("GET", "/entities/4")[2].count("</textarea>"), 1)

    def test_refuses_unknown_addresses_and_unreadable_requests(self):
        for method, path in (("GET", "/missing"), ("GET", "/tasks/99"), ("GET", "/tasks/x"),
                             ("POST", "/tasks/99/delete"), ("POST", "/")):
            with self.subTest(method=method, path=path):
                self.assertEqual(self.request(method, path)[0], 404)
        for length in ("-1", "x", str(web.BODY_LIMIT + 1)):
            with self.subTest(length=length):
                headers = {"Content-Length": length}
                self.assertEqual(self.request("POST", "/new/form", headers=headers)[0], 400)

    def test_port_in_use_is_reported(self):
        errors = io.StringIO()
        with redirect_stderr(errors):
            self.assertEqual(web.main(["--port", str(self.server.server_port)]), 1)
        self.assertIn("Could not listen on port", errors.getvalue())

    def test_command_prints_its_address_and_serves(self):
        process = subprocess.Popen(
            [sys.executable, "-B", str(WEB), "--port", "0"], stdout=subprocess.PIPE, text=True,
        )
        try:
            line = process.stdout.readline().strip()
            self.assertRegex(line, r"^Task page: http://127\.0\.0\.1:\d+/$")
            port = int(line.rstrip("/").rsplit(":", 1)[1])
            connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
            connection.request("GET", "/")
            self.assertEqual(connection.getresponse().status, 200)
            connection.close()
        finally:
            process.kill()
            process.wait(timeout=10)
            process.stdout.close()


if __name__ == "__main__":
    unittest.main()

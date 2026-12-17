"""A small local task page. Tasks are kept in memory while it runs."""

import argparse
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from itertools import count
import re
import sys
from urllib.parse import parse_qs, urlsplit

HOST = "127.0.0.1"
DEFAULT_PORT = 8765
TITLE_LIMIT = 40
NOTES_LIMIT = 500
BODY_LIMIT = 64 * 1024

SAMPLE_TASKS = (
    ("Order printer paper", "Two boxes of A4", False),
    ("Book meeting room", "Friday morning, six people", False),
    ("Renew parking permit", "", True),
)

STYLE = """
body { font-family: system-ui, sans-serif; margin: 2rem auto; max-width: 42rem; padding: 0 1rem; }
table { border-collapse: collapse; width: 100%; }
th, td { border-bottom: 1px solid #ccc; padding: .5rem; text-align: left; }
input, textarea { display: block; font: inherit; margin: .25rem 0 1rem; padding: .4rem; width: 100%; }
input[type=radio] { display: inline; width: auto; }
button { background: #1457a8; border: 0; color: #fff; font: inherit; margin-right: .5rem; padding: .5rem 1rem; }
form.inline { display: inline; }
footer { border-top: 1px solid #ccc; font-size: .85rem; margin-top: 3rem; padding-top: .5rem; }
"""


class TaskServer(ThreadingHTTPServer):
    daemon_threads = True
    # On Windows this option would let two servers share one port.
    allow_reuse_address = sys.platform != "win32"

    def __init__(self, port):
        super().__init__((HOST, port), TaskHandler)
        self.ids = count(1)
        self.tasks = {}
        for title, notes, done in SAMPLE_TASKS:
            self.add(title, notes, done)

    def add(self, title, notes, done=False):
        self.tasks[next(self.ids)] = {"title": title, "notes": notes, "done": done}


def validate(title, notes):
    if not title:
        return "ERR_VALIDATION: title is null or empty"
    if len(title) > TITLE_LIMIT:
        return f"ERR_VALIDATION: title exceeds varchar({TITLE_LIMIT})"
    if len(notes) > NOTES_LIMIT:
        return f"ERR_VALIDATION: notes exceeds varchar({NOTES_LIMIT})"
    return None


def task_form(action, button, title="", notes="", error=None):
    message = f'<p role="alert">{escape(error)}</p>' if error else ""
    return (
        f'{message}<form method="post" action="{action}">'
        f'<label for="title">Title</label><input id="title" name="title" value="{escape(title)}">'
        f'<textarea name="notes" rows="4">\n{escape(notes)}</textarea>'
        f"<button>{button}</button></form>"
    )


class TaskHandler(BaseHTTPRequestHandler):
    def log_message(self, *arguments):
        pass

    def page(self, heading, content, status=200):
        body = (
            '<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f"<title>{escape(heading)}</title><style>{STYLE}</style></head><body>"
            f'<header><a href="/">Tasks</a></header><main><h1>{escape(heading)}</h1>{content}</main>'
            '<footer><a href="/entities">Data index</a></footer></body></html>'
        ).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def redirect(self, location):
        self.send_response(303)
        self.send_header("Location", location)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def not_found(self):
        self.page("Not found", "<p>There is nothing at this address.</p>", 404)

    def find(self, path, pattern):
        """Return (id, task) when the path matches and the task exists."""
        match = re.fullmatch(pattern, path)
        number = int(match.group(1)) if match else None
        return number, self.server.tasks.get(number)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/":
            return self.show_list()
        if path == "/new":
            return self.page(
                "Create item",
                '<form action="/new/form"><label><input type="radio" name="type" value="standard" checked> '
                "Standard item</label><p><button>Next</button></p></form>",
            )
        if path == "/new/form":
            return self.page("Create item", task_form("/new/form", "Submit"))
        if path == "/entities":
            links = "".join(
                f'<li><a href="/entities/{number}">Entity {number}</a></li>'
                for number in sorted(self.server.tasks)
            )
            return self.page("Data index", f"<ul>{links}</ul>")
        if path == "/favicon.ico":
            self.send_response(204)
            return self.end_headers()
        number, task = self.find(path, r"/tasks/([0-9]{1,9})")
        if task:
            return self.show_task(number, task)
        number, task = self.find(path, r"/entities/([0-9]{1,9})")
        if task:
            return self.show_record(number, task)
        self.not_found()

    def show_list(self):
        rows = "".join(
            f'<tr><td><a href="/tasks/{number}">{escape(task["title"])}</a></td>'
            f'<td>{"CLOSED" if task["done"] else "OPEN"}</td></tr>'
            for number, task in sorted(self.server.tasks.items())
        ) or '<tr><td colspan="2">No tasks</td></tr>'
        self.page(
            "Tasks",
            f"<table><thead><tr><th>Task</th><th>State</th></tr></thead><tbody>{rows}</tbody></table>"
            '<p><a href="/new">New item</a></p>',
        )

    def show_task(self, number, task):
        self.page(
            task["title"],
            f'<p>Entity {number}</p><p>{escape(task["notes"]) or "No notes"}</p>'
            f'<p>Done: {"true" if task["done"] else "false"}</p>'
            f'<form class="inline" method="post" action="/tasks/{number}/done"><button>'
            f'{"Mark not done" if task["done"] else "Mark done"}</button></form>'
            f'<form class="inline" method="post" action="/tasks/{number}/delete"><button>Delete</button></form>',
        )

    def show_record(self, number, task, error=None):
        self.page(
            f"Entity {number}",
            task_form(f"/entities/{number}", "Persist", task["title"], task["notes"], error),
            400 if error else 200,
        )

    def do_POST(self):
        path = urlsplit(self.path).path
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = -1
        if not 0 <= length <= BODY_LIMIT:
            self.close_connection = True
            return self.page("Request refused", "<p>The request could not be read.</p>", 400)
        fields = parse_qs(self.rfile.read(length).decode("utf-8", "replace"), keep_blank_values=True)
        title = fields.get("title", [""])[0].strip()
        notes = fields.get("notes", [""])[0].replace("\r\n", "\n").strip()
        tasks = self.server.tasks

        if path == "/new/form":
            error = validate(title, notes)
            if error:
                return self.page("Create item", task_form(path, "Submit", error=error), 400)
            self.server.add(title, notes)
            return self.redirect("/")
        number, task = self.find(path, r"/entities/([0-9]{1,9})")
        if task:
            error = validate(title, notes)
            if error:
                return self.show_record(number, task, error)
            task.update(title=title, notes=notes)
            return self.redirect(path)
        number, task = self.find(path, r"/tasks/([0-9]{1,9})/done")
        if task:
            task["done"] = not task["done"]
            return self.redirect(f"/tasks/{number}")
        number, task = self.find(path, r"/tasks/([0-9]{1,9})/delete")
        if task:
            tasks.pop(number, None)
            return self.redirect("/")
        self.not_found()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Serve a small task page on this computer.")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help=f"port (default: {DEFAULT_PORT})")
    arguments = parser.parse_args(argv)
    try:
        server = TaskServer(arguments.port)
    except (OSError, OverflowError) as error:
        print(f"Could not listen on port {arguments.port}: {error}", file=sys.stderr)
        return 1
    print(f"Task page: http://{HOST}:{server.server_port}/", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())

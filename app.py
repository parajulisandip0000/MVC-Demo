from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

from controller import TaskController
from model import TaskModel


model = TaskModel()
controller = TaskController(model)


class MVCRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_url = urlparse(self.path)
        if parsed_url.path != "/":
            self.send_error(404, "Page not found")
            return

        query = parse_qs(parsed_url.query)
        editing_task_id = controller._parse_task_id(query.get("edit", [""])[0])
        html = controller.render_home_page(editing_task_id=editing_task_id).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(html)))
        self.end_headers()
        self.wfile.write(html)

    def do_POST(self):
        if self.path not in {"/add-task", "/edit-task", "/delete-task"}:
            self.send_error(404, "Page not found")
            return

        content_length = int(self.headers.get("Content-Length", "0"))
        request_body = self.rfile.read(content_length)
        if self.path == "/add-task":
            controller.handle_create_task(request_body)
        elif self.path == "/edit-task":
            controller.handle_edit_task(request_body)
        else:
            controller.handle_delete_task(request_body)

        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8000), MVCRequestHandler)
    print("Server running at http://127.0.0.1:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.server_close()

from pathlib import Path
from string import Template
from urllib.parse import parse_qs


class TaskController:
    """Coordinates between the model and the HTML view."""

    def __init__(self, model):
        self.model = model
        self.view_path = Path(__file__).with_name("index.html")

    def render_home_page(self, editing_task_id=None):
        tasks = self.model.get_tasks()
        task_items = "\n".join(
            self._render_task_item(
                task["id"],
                task["name"],
                is_editing=task["id"] == editing_task_id,
            )
            for task in tasks
        )
        template = Template(self.view_path.read_text(encoding="utf-8"))
        return template.substitute(task_items=task_items)

    def handle_create_task(self, request_body):
        form_data = parse_qs(request_body.decode("utf-8"))
        task_name = form_data.get("task", [""])[0]
        self.model.add_task(task_name)

    def handle_edit_task(self, request_body):
        form_data = parse_qs(request_body.decode("utf-8"))
        task_id = self._parse_task_id(form_data.get("task_id", [""])[0])
        task_name = form_data.get("task", [""])[0]
        if task_id is not None:
            self.model.edit_task(task_id, task_name)

    def handle_delete_task(self, request_body):
        form_data = parse_qs(request_body.decode("utf-8"))
        task_id = self._parse_task_id(form_data.get("task_id", [""])[0])
        if task_id is not None:
            self.model.delete_task(task_id)

    def _render_task_item(self, task_id, task_name, is_editing=False):
        escaped_name = self._escape(task_name)
        if is_editing:
            return f"""
            <li class="task-item editing">
                <form action="/edit-task" method="post" class="edit-form">
                    <input type="hidden" name="task_id" value="{task_id}">
                    <input type="text" name="task" value="{escaped_name}" required>
                    <div class="task-actions">
                        <button type="submit" class="secondary-button">Save</button>
                        <a href="/" class="link-button">Cancel</a>
                    </div>
                </form>
            </li>
            """.strip()

        return f"""
        <li class="task-item">
            <span class="task-name">{escaped_name}</span>
            <div class="task-actions">
                <form action="/" method="get" class="inline-form">
                    <input type="hidden" name="edit" value="{task_id}">
                    <button type="submit" class="secondary-button">Edit</button>
                </form>
                <form action="/delete-task" method="post" class="inline-form">
                    <input type="hidden" name="task_id" value="{task_id}">
                    <button type="submit" class="danger-button">Delete</button>
                </form>
            </div>
        </li>
        """.strip()

    def _parse_task_id(self, raw_task_id):
        try:
            return int(raw_task_id)
        except (TypeError, ValueError):
            return None

    def _escape(self, value):
        return (
            value.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
        )

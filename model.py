class TaskModel:
    """Simple in-memory model for storing tasks."""

    def __init__(self):
        self._next_id = 1
        self._tasks = []
        self.add_task("Learn what the Model does")
        self.add_task("See how the Controller handles requests")
        self.add_task("Render the View in HTML")

    def get_tasks(self):
        return [task.copy() for task in self._tasks]

    def add_task(self, task_name):
        cleaned_name = task_name.strip()
        if cleaned_name:
            self._tasks.append({"id": self._next_id, "name": cleaned_name})
            self._next_id += 1

    def edit_task(self, task_id, task_name):
        cleaned_name = task_name.strip()
        if not cleaned_name:
            return

        task = self._find_task(task_id)
        if task is not None:
            task["name"] = cleaned_name

    def delete_task(self, task_id):
        task = self._find_task(task_id)
        if task is not None:
            self._tasks.remove(task)

    def _find_task(self, task_id):
        for task in self._tasks:
            if task["id"] == task_id:
                return task
        return None

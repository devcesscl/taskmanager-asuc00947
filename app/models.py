from datetime import datetime


class Task:
    """Represents a single task in the task manager."""

    def __init__(self, task_id: int, title: str, description: str = "", priority: str = "media"):
        if not title or not title.strip():
            raise ValueError("El título de la tarea no puede estar vacío.")

        valid_priorities = {"alta", "media", "baja"}
        if priority not in valid_priorities:
            raise ValueError(f"Prioridad inválida. Use: {valid_priorities}")

        self.id = task_id
        self.title = title.strip()
        self.description = description.strip()
        self.priority = priority
        self.completed = False
        self.created_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    def complete(self):
        """Mark the task as completed."""
        self.completed = True

    def to_dict(self) -> dict:
        """Serialize the task to a dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority,
            "completed": self.completed,
            "created_at": self.created_at,
        }


class TaskRepository:
    """In-memory storage for tasks. Handles CRUD operations."""

    def __init__(self):
        self._tasks: dict[int, Task] = {}
        self._next_id: int = 1

    def add(self, title: str, description: str = "", priority: str = "media") -> Task:
        """Create and store a new task. Returns the created task."""
        task = Task(self._next_id, title, description, priority)
        self._tasks[self._next_id] = task
        self._next_id += 1
        return task

    def get_all(self) -> list[Task]:
        """Return all tasks ordered by id."""
        return list(self._tasks.values())

    def get_by_id(self, task_id: int) -> Task | None:
        """Return a task by its id, or None if not found."""
        return self._tasks.get(task_id)

    def complete_task(self, task_id: int) -> bool:
        """Mark a task as completed. Returns True on success."""
        task = self.get_by_id(task_id)
        if task is None:
            return False
        task.complete()
        return True

    def delete(self, task_id: int) -> bool:
        """Remove a task from the repository. Returns True on success."""
        if task_id not in self._tasks:
            return False
        del self._tasks[task_id]
        return True

    def count(self) -> int:
        """Return the total number of tasks."""
        return len(self._tasks)

    def count_completed(self) -> int:
        """Return the number of completed tasks."""
        return sum(1 for t in self._tasks.values() if t.completed)

    def filter_by_priority(self, priority: str) -> list[Task]:
        """Return tasks filtered by priority level."""
        return [t for t in self._tasks.values() if t.priority == priority]

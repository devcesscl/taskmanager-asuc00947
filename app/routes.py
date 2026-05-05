from flask import Blueprint, jsonify, render_template, request

from app.models import TaskRepository

main = Blueprint("main", __name__)

# Shared repository instance (application-level state)
repo = TaskRepository()


@main.route("/")
def index():
    """Render the main task manager page."""
    tasks = [t.to_dict() for t in repo.get_all()]
    stats = {
        "total": repo.count(),
        "completed": repo.count_completed(),
        "pending": repo.count() - repo.count_completed(),
    }
    return render_template("index.html", tasks=tasks, stats=stats)


@main.route("/api/tasks", methods=["GET"])
def list_tasks():
    """Return all tasks as JSON."""
    priority_filter = request.args.get("priority")
    if priority_filter:
        tasks = repo.filter_by_priority(priority_filter)
    else:
        tasks = repo.get_all()
    return jsonify([t.to_dict() for t in tasks])


@main.route("/api/tasks", methods=["POST"])
def create_task():
    """Create a new task from JSON body."""
    data = request.get_json(silent=True) or {}
    title = data.get("title", "").strip()
    description = data.get("description", "")
    priority = data.get("priority", "media")

    if not title:
        return jsonify({"error": "El campo 'title' es requerido."}), 400

    try:
        task = repo.add(title, description, priority)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    return jsonify(task.to_dict()), 201


@main.route("/api/tasks/<int:task_id>/complete", methods=["PATCH"])
def complete_task(task_id: int):
    """Mark a task as completed."""
    success = repo.complete_task(task_id)
    if not success:
        return jsonify({"error": "Tarea no encontrada."}), 404
    task = repo.get_by_id(task_id)
    return jsonify(task.to_dict())


@main.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id: int):
    """Delete a task by id."""
    success = repo.delete(task_id)
    if not success:
        return jsonify({"error": "Tarea no encontrada."}), 404
    return jsonify({"message": f"Tarea {task_id} eliminada correctamente."})


@main.route("/api/stats", methods=["GET"])
def get_stats():
    """Return task statistics."""
    return jsonify({
        "total": repo.count(),
        "completed": repo.count_completed(),
        "pending": repo.count() - repo.count_completed(),
    })

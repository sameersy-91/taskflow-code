from flask import Flask, request, jsonify

app = Flask(__name__)

# Sample in-memory task storage
tasks = []
next_id = 1


@app.route("/tasks", methods=["GET"])
def get_tasks():
    """Return all tasks, optionally filtered by priority and completion status."""
    priority = request.args.get("priority")
    completed = request.args.get("completed")

    if priority is not None:
        allowed_priorities = {"low", "medium", "high"}
        if priority not in allowed_priorities:
            return jsonify({
                "error": "Invalid priority. Use low, medium, or high."
            }), 400

    if completed is not None:
        if completed not in {"true", "false"}:
            return jsonify({
                "error": "Invalid completed value. Use true or false."
            }), 400

    filtered_tasks = tasks

    if priority is not None:
        filtered_tasks = [
            task for task in filtered_tasks
            if task["priority"] == priority
        ]

    if completed is not None:
        completed_value = completed == "true"
        filtered_tasks = [
            task for task in filtered_tasks
            if task["completed"] is completed_value
        ]

    return jsonify(filtered_tasks), 200


@app.route("/tasks", methods=["POST"])
def create_task():
    """Create a new task."""
    global next_id

    data = request.get_json()

    if not data or not data.get("title"):
        return jsonify({
            "error": "A task title is required."
        }), 400

    task = {
        "id": next_id,
        "title": data["title"],
        "description": data.get("description", ""),
        "priority": data.get("priority", "medium"),
        "completed": False
    }

    tasks.append(task)
    next_id += 1

    return jsonify(task), 201


@app.route("/tasks/<int:task_id>/complete", methods=["PUT"])
def complete_task(task_id):
    """Mark a task as complete."""

    for task in tasks:
        if task["id"] == task_id:
            task["completed"] = True
            return jsonify(task), 200

    return jsonify({
        "error": "Task not found."
    }), 404


@app.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    """Delete a task."""

    for task in tasks:
        if task["id"] == task_id:
            tasks.remove(task)
            return "", 204

    return jsonify({
        "error": "Task not found."
    }), 404


if __name__ == "__main__":
    app.run(debug=True)

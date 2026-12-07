
from flask import Flask, request, jsonify

app = Flask(__name__)

tasks = {}
next_id = 1


def validate_task(data):

    if not isinstance(data, dict):
        return "Valid JSON required"

    if "title" in data:
        if not isinstance(data["title"], str) or not data["title"].strip():
            return "Title must be a non-empty string"

    if "done" in data:
        if not isinstance(data["done"], bool):
            return "Done must be true or false"

    if "description" in data:
        if not isinstance(data["description"], str):
            return "Description must be a string"

    return None


@app.route("/tasks", methods=["GET", "POST"])
def view_tasks():

    global next_id

    if request.method == "GET":
        return jsonify(list(tasks.values())), 200

    elif request.method == "POST":

        message = request.get_json(silent=True)

        error = validate_task(message)

        if error:
            return jsonify(error=error), 400

        if "title" not in message:
            return jsonify(error="Title required"), 400

        new_task = {
            "id": next_id,
            "title": message["title"].strip(),
            "description": message.get("description", ""),
            "done": message.get("done", False)
        }

        tasks[next_id] = new_task
        next_id += 1

        return jsonify(new_task), 201


@app.route("/tasks/<int:task_id>", methods=["GET", "PUT", "DELETE"])
def task_operation(task_id):

    if task_id not in tasks:
        return jsonify(error="task not found"), 404

    if request.method == "GET":
        return jsonify(tasks[task_id]), 200

    elif request.method == "PUT":

        message = request.get_json(silent=True)

        error = validate_task(message)

        if error:
            return jsonify(error=error), 400

        if not message:
            return jsonify(error="No fields to update"), 400

        updated_task = tasks[task_id].copy()

        if "title" in message:
            updated_task["title"] = message["title"].strip()

        if "description" in message:
            updated_task["description"] = message["description"]

        if "done" in message:
            updated_task["done"] = message["done"]

        tasks[task_id] = updated_task

        return jsonify(updated_task), 200

    elif request.method == "DELETE":

        del tasks[task_id]

        return "", 204


@app.errorhandler(404)
def not_found(error):
    return jsonify(error="route not found"), 404


@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify(error="method not allowed"), 405


if __name__ == "__main__":
    app.run(debug=True)


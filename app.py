import os

from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = os.environ["DATABASE_URL"]

db = SQLAlchemy(app)
migrate = Migrate(app, db)



class User(db.Model):
    __tablename__ = "users" 

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    tasks = db.relationship("Task", backref="owner")

    def to_dict(self):
        return {"id": self.id, "name": self.name, "email": self.email}


class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default="")
    done = db.Column(db.Boolean, default=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "done": self.done,
            "user_id": self.user_id,
        }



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


def validate_user(data):
    if not isinstance(data, dict):
        return "Valid JSON required"

    for field in ("name", "email"):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            return f"{field.capitalize()} must be a non-empty string"

    return None



@app.route("/users", methods=["POST"])
def create_user():
    data = request.get_json(silent=True)

    error = validate_user(data)
    if error:
        return jsonify(error=error), 400

    user = User(name=data["name"].strip(), email=data["email"].strip())
    db.session.add(user)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(error="Email already exists"), 409

    return jsonify(user.to_dict()), 201


@app.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return jsonify(error="User not found"), 404
    return jsonify(user.to_dict()), 200


@app.route("/users/<int:user_id>/tasks", methods=["GET"])
def get_user_tasks(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return jsonify(error="User not found"), 404
    return jsonify([t.to_dict() for t in user.tasks]), 200



@app.route("/tasks", methods=["POST"])
def create_task():
    data = request.get_json(silent=True)

    error = validate_task(data)
    if error:
        return jsonify(error=error), 400

    if "title" not in data:
        return jsonify(error="Title required"), 400

    user_id = data.get("user_id")
    if isinstance(user_id, bool) or not isinstance(user_id, int):
        return jsonify(error="user_id must be an integer"), 400

    if db.session.get(User, user_id) is None:
        return jsonify(error="User not found"), 404

    task = Task(
        title=data["title"].strip(),
        description=data.get("description", ""),
        done=data.get("done", False),
        user_id=user_id,
    )
    db.session.add(task)
    db.session.commit()
    return jsonify(task.to_dict()), 201


@app.route("/tasks", methods=["GET"])
def list_tasks():
    query = Task.query

    status = request.args.get("status")
    if status is not None:
        if status == "done":
            query = query.filter(Task.done.is_(True))
        elif status == "pending":
            query = query.filter(Task.done.is_(False))
        else:
            return jsonify(error="Status must be 'done' or 'pending'"), 400

    user_id = request.args.get("user_id")
    if user_id is not None:
        try:
            user_id = int(user_id)
        except ValueError:
            return jsonify(error="user_id must be an integer"), 400
        query = query.filter(Task.user_id == user_id)

    tasks = query.order_by(Task.id).all()
    return jsonify([t.to_dict() for t in tasks]), 200


@app.route("/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):
    task = db.session.get(Task, task_id)
    if task is None:
        return jsonify(error="Task not found"), 404
    return jsonify(task.to_dict()), 200


@app.route("/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    task = db.session.get(Task, task_id)
    if task is None:
        return jsonify(error="Task not found"), 404

    data = request.get_json(silent=True)

    error = validate_task(data)
    if error:
        return jsonify(error=error), 400

    if not data:
        return jsonify(error="No fields to update"), 400

    if "title" in data:
        task.title = data["title"].strip()
    if "description" in data:
        task.description = data["description"]
    if "done" in data:
        task.done = data["done"]

    db.session.commit()
    return jsonify(task.to_dict()), 200


@app.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    task = db.session.get(Task, task_id)
    if task is None:
        return jsonify(error="Task not found"), 404

    db.session.delete(task)
    db.session.commit()
    return "", 204



@app.route("/stats", methods=["GET"])
def stats():
    rows = db.session.execute(text("""
        SELECT users.id, users.name, COUNT(tasks.id) AS task_count
        FROM users
        LEFT JOIN tasks ON tasks.user_id = users.id
        GROUP BY users.id, users.name
        ORDER BY users.id
    """)).fetchall()

    return jsonify([
        {"user_id": r.id, "name": r.name, "task_count": r.task_count}
        for r in rows
    ]), 200



@app.errorhandler(404)
def not_found(error):
    return jsonify(error="Route not found"), 404


@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify(error="Method not allowed"), 405


@app.errorhandler(500)
def server_error(error):
    db.session.rollback()
    return jsonify(error="Internal server error"), 500


if __name__ == "__main__":
    app.run(debug=True)

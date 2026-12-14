# Task Manager API (v2)

A REST API built with Flask, SQLAlchemy and PostgreSQL for managing tasks that belong to users. Version 1 kept tasks in memory; version 2 stores everything in Postgres, links tasks to users with a foreign key, and manages the schema with migrations (Flask-Migrate / Alembic). All responses are JSON, including errors.

## Database schema

![Database schema: users and tasks](docs/schema.png)

One user owns many tasks. `tasks.user_id` is a foreign key to `users.id`, and `users.email` is unique.

## Setup

```bash
pip install -r requirements.txt

# Point the app at your Postgres database (do NOT put this in code)
export DATABASE_URL="postgresql://USER:PASSWORD@HOST:5432/DBNAME"

# Create the tables from the migration scripts
flask --app app db upgrade

# Run
python app.py
```

The server starts at `http://127.0.0.1:5000`. See `.env.example` for the expected variable. The URL must start with `postgresql://`.

## Endpoints

| Method | URL | Description | Success |
|---|---|---|---|
| POST | `/users` | Create a user | 201 |
| GET | `/users/<id>` | Get one user | 200 |
| GET | `/users/<id>/tasks` | List one user's tasks | 200 |
| POST | `/tasks` | Create a task (body includes `user_id`) | 201 |
| GET | `/tasks` | List tasks, with optional filters | 200 |
| GET | `/tasks/<id>` | Get one task | 200 |
| PUT | `/tasks/<id>` | Update a task (partial updates allowed) | 200 |
| DELETE | `/tasks/<id>` | Delete a task | 204 (empty body) |
| GET | `/stats` | Task count per user (raw SQL `LEFT JOIN`) | 200 |

JSON keys are returned in alphabetical order (Flask's default).

### POST /users

```bash
curl -X POST http://127.0.0.1:5000/users \
  -H "Content-Type: application/json" \
  -d '{"name": "Asha", "email": "asha@mail.com"}'
```

```json
{"email": "asha@mail.com", "id": 1, "name": "Asha"}
```

### GET /users/1

```bash
curl http://127.0.0.1:5000/users/1
```

```json
{"email": "asha@mail.com", "id": 1, "name": "Asha"}
```

### POST /tasks

```bash
curl -X POST http://127.0.0.1:5000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Learn SQL", "user_id": 1}'
```

```json
{"description": "", "done": false, "id": 1, "title": "Learn SQL", "user_id": 1}
```

`description` is optional (default `""`) and `done` is optional (default `false`).

### GET /tasks (with filters)

All filters are optional and can be combined.

| Parameter | Values | Effect |
|---|---|---|
| `status` | `done` or `pending` | Only completed / not completed tasks |
| `user_id` | an integer | Only that user's tasks |

```bash
curl "http://127.0.0.1:5000/tasks"
curl "http://127.0.0.1:5000/tasks?status=pending"
curl "http://127.0.0.1:5000/tasks?status=pending&user_id=1"
```

```json
[{"description": "", "done": false, "id": 1, "title": "Learn SQL", "user_id": 1}]
```

An invalid value (for example `?status=banana`) returns `400` instead of silently returning everything.

### GET /users/1/tasks

```bash
curl http://127.0.0.1:5000/users/1/tasks
```

```json
[{"description": "", "done": false, "id": 1, "title": "Learn SQL", "user_id": 1}]
```

### PUT /tasks/1

Only the fields you send are changed.

```bash
curl -X PUT http://127.0.0.1:5000/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{"done": true}'
```

```json
{"description": "", "done": true, "id": 1, "title": "Learn SQL", "user_id": 1}
```

### DELETE /tasks/1

```bash
curl -X DELETE http://127.0.0.1:5000/tasks/1
```

Returns status `204` with no body.

### GET /stats

Each user's task count. Users with no tasks appear with `0`.

```bash
curl http://127.0.0.1:5000/stats
```

```json
[{"name": "Asha", "task_count": 2, "user_id": 1}, {"name": "Ravi", "task_count": 0, "user_id": 2}]
```

## Errors

All errors are JSON: `{"error": "<message>"}`.

| Situation | Status | Message |
|---|---|---|
| Body missing or not a valid JSON object | 400 | `Valid JSON required` |
| `title` missing on create | 400 | `Title required` |
| `title` empty or not a string | 400 | `Title must be a non-empty string` |
| `done` is not a boolean | 400 | `Done must be true or false` |
| `description` is not a string | 400 | `Description must be a string` |
| `user_id` missing or not an integer | 400 | `user_id must be an integer` |
| User `name` / `email` missing or empty | 400 | `Name must be a non-empty string` / `Email must be a non-empty string` |
| PUT with an empty body `{}` | 400 | `No fields to update` |
| Invalid `status` filter | 400 | `Status must be 'done' or 'pending'` |
| Invalid `user_id` filter | 400 | `user_id must be an integer` |
| Task id does not exist | 404 | `Task not found` |
| User id does not exist (including `user_id` in POST /tasks) | 404 | `User not found` |
| Unknown URL | 404 | `Route not found` |
| Wrong method on a route | 405 | `Method not allowed` |
| Email already registered | 409 | `Email already exists` |
| Unexpected server error (session rolled back) | 500 | `Internal server error` |

## Design decisions

- **Unknown `user_id` on POST /tasks returns 404**, not 400. The request is well-formed; the user it refers to does not exist, so the resource is "not found".
- **Duplicate email returns 409 Conflict.** The unique constraint is enforced by the database; the app catches `IntegrityError`, rolls back the session, and returns a clean JSON error.
- **PUT accepts partial updates.** Strictly, PUT means "replace the whole resource" and PATCH is for partial changes. This API deliberately keeps PUT partial for simplicity.
- **Deleting a user:** the foreign key uses the database default (the delete is refused while the user still has tasks). There is no `DELETE /users` endpoint yet; if one is added, `ON DELETE CASCADE` would be the alternative.
- **Table names are plural (`users`, `tasks`)** because `user` is a reserved word in PostgreSQL.
- **Credentials come from an environment variable.** The database URL is never stored in the code or the repository.
- **Migrations are committed.** The `migrations/` folder is part of the project, so anyone can rebuild the schema with `flask db upgrade`.

## Project structure

```
app.py              # models, routes, error handlers
migrations/         # Alembic migration scripts
docs/schema.png     # database diagram
requirements.txt
.env.example
```

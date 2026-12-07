# Task Manager API

A small REST API built with Flask for managing tasks. It supports creating, reading, updating and deleting tasks, with manual input validation and JSON error responses. Tasks are stored **in memory**, so they are lost when the server restarts. This project focuses on REST and Flask mechanics, not persistence.

## Run it

```bash
pip install flask
python app.py
```

The server starts at `http://127.0.0.1:5000`.

## The task object

```json
{"id": 1, "title": "Learn Flask", "description": "Finish CRUD", "done": false}
```

| Field | Rules |
|---|---|
| `id` | Created by the server. Never sent by the client. Ids are never reused after a delete. |
| `title` | Required on create. Must be a non-empty string (surrounding spaces are trimmed). |
| `description` | Optional string. Defaults to `""`. |
| `done` | Optional boolean (`true` or `false`). Defaults to `false`. |

## Endpoints

| Method | URL | Description | Success |
|---|---|---|---|
| POST | `/tasks` | Create a task | 201 |
| GET | `/tasks` | List all tasks | 200 |
| GET | `/tasks/<id>` | Get one task | 200 |
| PUT | `/tasks/<id>` | Update a task | 200 |
| DELETE | `/tasks/<id>` | Delete a task | 204 (empty body) |

### POST /tasks

```bash
curl -X POST http://127.0.0.1:5000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Learn Flask", "description": "Finish CRUD"}'
```

```json
{"description": "Finish CRUD", "done": false, "id": 1, "title": "Learn Flask"}
```

### GET /tasks

```bash
curl http://127.0.0.1:5000/tasks
```

```json
[{"description": "Finish CRUD", "done": false, "id": 1, "title": "Learn Flask"}]
```

### GET /tasks/1

```bash
curl http://127.0.0.1:5000/tasks/1
```

```json
{"description": "Finish CRUD", "done": false, "id": 1, "title": "Learn Flask"}
```

### PUT /tasks/1

Only the fields you send are changed. Other fields keep their current values.

```bash
curl -X PUT http://127.0.0.1:5000/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{"done": true}'
```

```json
{"description": "Finish CRUD", "done": true, "id": 1, "title": "Learn Flask"}
```

> **Design note:** strictly, PUT means "replace the whole resource" and partial updates belong to PATCH. This API deliberately accepts partial updates on PUT for simplicity.

### DELETE /tasks/1

```bash
curl -X DELETE http://127.0.0.1:5000/tasks/1
```

Returns status `204` with no body.

## Errors

All errors are JSON.

| Situation | Status | Body |
|---|---|---|
| Task id does not exist (GET, PUT, DELETE) | 404 | `{"error": "task not found"}` |
| Body missing or not a valid JSON object | 400 | `{"error": "Valid JSON required"}` |
| `title` missing on create | 400 | `{"error": "Title required"}` |
| `title` empty or not a string | 400 | `{"error": "Title must be a non-empty string"}` |
| `done` is not a boolean | 400 | `{"error": "Done must be true or false"}` |
| `description` is not a string | 400 | `{"error": "Description must be a string"}` |
| PUT with an empty body `{}` | 400 | `{"error": "No fields to update"}` |
| Unknown URL | 404 | `{"error": "route not found"}` |
| Wrong method on a route (e.g. PATCH) | 405 | `{"error": "method not allowed"}` |

## Limitations

- Data is stored in memory and resets on restart.
- Flask's built-in server is for development only. Use gunicorn or similar for production.

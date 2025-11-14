# Flask Comments App

A RESTful Flask application for managing comments on tasks.

## Project Structure

```
flask_comments_app/
├── app/
│   ├── __init__.py
│   ├── models.py
│   ├── routes.py
│   └── config.py
├── tests/
│   └── test_comments.py
├── run.py
├── requirements.txt
└── README.md
```

## Setup

1. Create a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Application

```bash
export FLASK_APP=run.py
flask run
# or
python run.py
```

The API will be available at `http://127.0.0.1:5001/api`

**Note**: Port 5000 is often used by macOS AirPlay Receiver. If you need to use port 5000, you can change it in `run.py`.

## API Endpoints

### Tasks

- `POST /api/tasks` - Create a new task
- `GET /api/tasks` - List all tasks
- `GET /api/tasks/<task_id>` - Get a specific task
- `PUT /api/tasks/<task_id>` - Update a task
- `DELETE /api/tasks/<task_id>` - Delete a task

### Comments

- `POST /api/tasks/<task_id>/comments` - Create a comment for a task
- `GET /api/tasks/<task_id>/comments` - List comments for a task (supports `limit` and `offset` query params)
- `GET /api/tasks/<task_id>/comments/<comment_id>` - Get a specific comment
- `PUT /api/tasks/<task_id>/comments/<comment_id>` - Update a comment
- `DELETE /api/tasks/<task_id>/comments/<comment_id>` - Delete a comment

## Example Requests

### Create a task:
```bash
curl -X POST http://127.0.0.1:5001/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"My Task"}'
```

### Create a comment:
```bash
curl -X POST http://127.0.0.1:5001/api/tasks/1/comments \
  -H "Content-Type: application/json" \
  -d '{"author":"Alice","content":"Hello"}'
```

### Get comments:
```bash
curl http://127.0.0.1:5001/api/tasks/1/comments
```

### Update a comment:
```bash
curl -X PUT http://127.0.0.1:5001/api/tasks/1/comments/1 \
  -H "Content-Type: application/json" \
  -d '{"content":"Updated."}'
```

### Delete a comment:
```bash
curl -X DELETE http://127.0.0.1:5001/api/tasks/1/comments/1
```

### Update a task:
```bash
curl -X PUT http://127.0.0.1:5001/api/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{"title":"Updated Task","description":"New description"}'
```

### Delete a task:
```bash
curl -X DELETE http://127.0.0.1:5001/api/tasks/1
```

## Running Tests

```bash
pytest -q
```

## Design Notes

- **Data Model**: Task and Comment models with foreign key relationship and cascade delete
- **API Design**: RESTful nested routes for clear resource associations
- **Validation**: Lightweight manual validation for required fields
- **Pagination**: Supported on comment list endpoint via `limit` and `offset` query parameters
- **Testing**: Uses in-memory SQLite for fast, isolated tests


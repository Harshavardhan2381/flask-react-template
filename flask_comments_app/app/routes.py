from flask import Blueprint, request, jsonify, abort
from . import db
from .models import Task, Comment

bp = Blueprint("api", __name__)

# Helper: get task or 404
def get_task_or_404(task_id):
    task = Task.query.get(task_id)
    if not task:
        abort(404, description=f"Task {task_id} not found")
    return task

# Create a comment for a given task
@bp.route("/tasks/<int:task_id>/comments", methods=["POST"])
def create_comment(task_id):
    task = get_task_or_404(task_id)
    data = request.get_json() or {}
    author = data.get("author")
    content = data.get("content")
    if not author or not content:
        return jsonify({"error": "author and content are required"}), 400

    comment = Comment(task_id=task.id, author=author, content=content)
    db.session.add(comment)
    db.session.commit()
    return jsonify(comment.to_dict()), 201

# List comments for a task
@bp.route("/tasks/<int:task_id>/comments", methods=["GET"])
def list_comments(task_id):
    task = get_task_or_404(task_id)
    # Optional pagination
    limit = int(request.args.get("limit", 50))
    offset = int(request.args.get("offset", 0))
    comments = task.comments.order_by(Comment.created_at.asc()).offset(offset).limit(limit).all()
    return jsonify([c.to_dict() for c in comments]), 200

# Get single comment
@bp.route("/tasks/<int:task_id>/comments/<int:comment_id>", methods=["GET"])
def get_comment(task_id, comment_id):
    get_task_or_404(task_id)
    comment = Comment.query.filter_by(id=comment_id, task_id=task_id).first()
    if not comment:
        abort(404, description="Comment not found")
    return jsonify(comment.to_dict()), 200

# Update comment
@bp.route("/tasks/<int:task_id>/comments/<int:comment_id>", methods=["PUT", "PATCH"])
def update_comment(task_id, comment_id):
    get_task_or_404(task_id)
    comment = Comment.query.filter_by(id=comment_id, task_id=task_id).first()
    if not comment:
        abort(404, description="Comment not found")
    data = request.get_json() or {}
    content = data.get("content")
    author = data.get("author")
    if content is None and author is None:
        return jsonify({"error": "provide content or author to update"}), 400
    if content is not None:
        comment.content = content
    if author is not None:
        comment.author = author
    db.session.commit()
    return jsonify(comment.to_dict()), 200

# Delete comment
@bp.route("/tasks/<int:task_id>/comments/<int:comment_id>", methods=["DELETE"])
def delete_comment(task_id, comment_id):
    get_task_or_404(task_id)
    comment = Comment.query.filter_by(id=comment_id, task_id=task_id).first()
    if not comment:
        abort(404, description="Comment not found")
    db.session.delete(comment)
    db.session.commit()
    return jsonify({"message": "deleted"}), 200

# Extra helper endpoints to support testing/usage: create a task and list tasks
@bp.route("/tasks", methods=["POST"])
def create_task():
    data = request.get_json() or {}
    title = data.get("title")
    if not title:
        return jsonify({"error": "title required"}), 400
    description = data.get("description")
    task = Task(title=title, description=description)
    db.session.add(task)
    db.session.commit()
    return jsonify(task.to_dict()), 201

@bp.route("/tasks", methods=["GET"])
def list_tasks():
    tasks = Task.query.order_by(Task.created_at.desc()).all()
    return jsonify([t.to_dict() for t in tasks]), 200

@bp.route("/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):
    task = get_task_or_404(task_id)
    return jsonify(task.to_dict()), 200

@bp.route("/tasks/<int:task_id>", methods=["PUT", "PATCH"])
def update_task(task_id):
    task = get_task_or_404(task_id)
    data = request.get_json() or {}
    title = data.get("title")
    description = data.get("description")
    if title is None and description is None:
        return jsonify({"error": "provide title or description to update"}), 400
    if title is not None:
        task.title = title
    if description is not None:
        task.description = description
    db.session.commit()
    return jsonify(task.to_dict()), 200

@bp.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    task = get_task_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    return jsonify({"message": "deleted"}), 200


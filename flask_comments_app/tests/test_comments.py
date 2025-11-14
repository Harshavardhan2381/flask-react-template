import pytest
import json
from app import create_app, db
from app.config import TestConfig

@pytest.fixture
def app():
    app = create_app(config_object="app.config.TestConfig")
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def create_task(client, title="Test task", description=None):
    payload = {"title": title}
    if description:
        payload["description"] = description
    rv = client.post("/api/tasks", data=json.dumps(payload), content_type="application/json")
    assert rv.status_code == 201
    return rv.get_json()

def create_comment(client, task_id, author="Alice", content="Test comment"):
    payload = {"author": author, "content": content}
    rv = client.post(f"/api/tasks/{task_id}/comments", 
                     data=json.dumps(payload), 
                     content_type="application/json")
    assert rv.status_code == 201
    return rv.get_json()

# Test CREATE comment
def test_create_comment_success(client):
    """Test successfully creating a comment for a task"""
    task = create_task(client)
    payload = {"author": "Alice", "content": "This is a comment"}
    rv = client.post(f"/api/tasks/{task['id']}/comments", 
                     data=json.dumps(payload), 
                     content_type="application/json")
    assert rv.status_code == 201
    comment = rv.get_json()
    assert comment["author"] == "Alice"
    assert comment["content"] == "This is a comment"
    assert comment["task_id"] == task["id"]
    assert "id" in comment
    assert "created_at" in comment

def test_create_comment_missing_author(client):
    """Test creating comment without author field"""
    task = create_task(client)
    payload = {"content": "Comment without author"}
    rv = client.post(f"/api/tasks/{task['id']}/comments", 
                     data=json.dumps(payload), 
                     content_type="application/json")
    assert rv.status_code == 400
    assert "error" in rv.get_json()

def test_create_comment_missing_content(client):
    """Test creating comment without content field"""
    task = create_task(client)
    payload = {"author": "Bob"}
    rv = client.post(f"/api/tasks/{task['id']}/comments", 
                     data=json.dumps(payload), 
                     content_type="application/json")
    assert rv.status_code == 400
    assert "error" in rv.get_json()

def test_create_comment_empty_fields(client):
    """Test creating comment with empty fields"""
    task = create_task(client)
    payload = {}
    rv = client.post(f"/api/tasks/{task['id']}/comments", 
                     data=json.dumps(payload), 
                     content_type="application/json")
    assert rv.status_code == 400

def test_create_comment_nonexistent_task(client):
    """Test creating comment for non-existent task"""
    payload = {"author": "Alice", "content": "Test"}
    rv = client.post("/api/tasks/9999/comments", 
                     data=json.dumps(payload), 
                     content_type="application/json")
    assert rv.status_code == 404

# Test READ comments
def test_list_comments_empty(client):
    """Test listing comments for task with no comments"""
    task = create_task(client)
    rv = client.get(f"/api/tasks/{task['id']}/comments")
    assert rv.status_code == 200
    comments = rv.get_json()
    assert isinstance(comments, list)
    assert len(comments) == 0

def test_list_comments_multiple(client):
    """Test listing multiple comments"""
    task = create_task(client)
    comment1 = create_comment(client, task["id"], "Alice", "First comment")
    comment2 = create_comment(client, task["id"], "Bob", "Second comment")
    
    rv = client.get(f"/api/tasks/{task['id']}/comments")
    assert rv.status_code == 200
    comments = rv.get_json()
    assert len(comments) == 2
    assert any(c["id"] == comment1["id"] for c in comments)
    assert any(c["id"] == comment2["id"] for c in comments)

def test_list_comments_pagination(client):
    """Test comment list pagination"""
    task = create_task(client)
    # Create 5 comments
    for i in range(5):
        create_comment(client, task["id"], f"Author{i}", f"Comment {i}")
    
    # Test limit
    rv = client.get(f"/api/tasks/{task['id']}/comments?limit=2")
    assert rv.status_code == 200
    comments = rv.get_json()
    assert len(comments) == 2
    
    # Test offset
    rv = client.get(f"/api/tasks/{task['id']}/comments?limit=2&offset=2")
    assert rv.status_code == 200
    comments = rv.get_json()
    assert len(comments) == 2

def test_get_comment_success(client):
    """Test getting a specific comment"""
    task = create_task(client)
    comment = create_comment(client, task["id"], "Alice", "Test comment")
    
    rv = client.get(f"/api/tasks/{task['id']}/comments/{comment['id']}")
    assert rv.status_code == 200
    retrieved = rv.get_json()
    assert retrieved["id"] == comment["id"]
    assert retrieved["author"] == "Alice"
    assert retrieved["content"] == "Test comment"

def test_get_comment_nonexistent(client):
    """Test getting non-existent comment"""
    task = create_task(client)
    rv = client.get(f"/api/tasks/{task['id']}/comments/9999")
    assert rv.status_code == 404

def test_get_comment_wrong_task(client):
    """Test getting comment with wrong task_id"""
    task1 = create_task(client, "Task 1")
    task2 = create_task(client, "Task 2")
    comment = create_comment(client, task1["id"], "Alice", "Comment")
    
    rv = client.get(f"/api/tasks/{task2['id']}/comments/{comment['id']}")
    assert rv.status_code == 404

# Test UPDATE comment
def test_update_comment_content(client):
    """Test updating comment content"""
    task = create_task(client)
    comment = create_comment(client, task["id"], "Alice", "Original content")
    
    rv = client.put(f"/api/tasks/{task['id']}/comments/{comment['id']}",
                    data=json.dumps({"content": "Updated content"}),
                    content_type="application/json")
    assert rv.status_code == 200
    updated = rv.get_json()
    assert updated["content"] == "Updated content"
    assert updated["author"] == "Alice"  # Author unchanged

def test_update_comment_author(client):
    """Test updating comment author"""
    task = create_task(client)
    comment = create_comment(client, task["id"], "Alice", "Content")
    
    rv = client.put(f"/api/tasks/{task['id']}/comments/{comment['id']}",
                    data=json.dumps({"author": "Bob"}),
                    content_type="application/json")
    assert rv.status_code == 200
    updated = rv.get_json()
    assert updated["author"] == "Bob"
    assert updated["content"] == "Content"  # Content unchanged

def test_update_comment_both_fields(client):
    """Test updating both author and content"""
    task = create_task(client)
    comment = create_comment(client, task["id"], "Alice", "Original")
    
    rv = client.put(f"/api/tasks/{task['id']}/comments/{comment['id']}",
                    data=json.dumps({"author": "Bob", "content": "Updated"}),
                    content_type="application/json")
    assert rv.status_code == 200
    updated = rv.get_json()
    assert updated["author"] == "Bob"
    assert updated["content"] == "Updated"

def test_update_comment_empty_payload(client):
    """Test updating comment with empty payload"""
    task = create_task(client)
    comment = create_comment(client, task["id"], "Alice", "Content")
    
    rv = client.put(f"/api/tasks/{task['id']}/comments/{comment['id']}",
                    data=json.dumps({}),
                    content_type="application/json")
    assert rv.status_code == 400

def test_update_comment_nonexistent(client):
    """Test updating non-existent comment"""
    task = create_task(client)
    rv = client.put(f"/api/tasks/{task['id']}/comments/9999",
                    data=json.dumps({"content": "Updated"}),
                    content_type="application/json")
    assert rv.status_code == 404

def test_update_comment_patch_method(client):
    """Test updating comment using PATCH method"""
    task = create_task(client)
    comment = create_comment(client, task["id"], "Alice", "Original")
    
    rv = client.patch(f"/api/tasks/{task['id']}/comments/{comment['id']}",
                      data=json.dumps({"content": "Patched"}),
                      content_type="application/json")
    assert rv.status_code == 200
    updated = rv.get_json()
    assert updated["content"] == "Patched"

# Test DELETE comment
def test_delete_comment_success(client):
    """Test successfully deleting a comment"""
    task = create_task(client)
    comment = create_comment(client, task["id"], "Alice", "To be deleted")
    
    rv = client.delete(f"/api/tasks/{task['id']}/comments/{comment['id']}")
    assert rv.status_code == 200
    response = rv.get_json()
    assert response["message"] == "deleted"
    
    # Verify comment is deleted
    rv = client.get(f"/api/tasks/{task['id']}/comments/{comment['id']}")
    assert rv.status_code == 404

def test_delete_comment_nonexistent(client):
    """Test deleting non-existent comment"""
    task = create_task(client)
    rv = client.delete(f"/api/tasks/{task['id']}/comments/9999")
    assert rv.status_code == 404

def test_delete_comment_wrong_task(client):
    """Test deleting comment with wrong task_id"""
    task1 = create_task(client, "Task 1")
    task2 = create_task(client, "Task 2")
    comment = create_comment(client, task1["id"], "Alice", "Comment")
    
    rv = client.delete(f"/api/tasks/{task2['id']}/comments/{comment['id']}")
    assert rv.status_code == 404

# Test full CRUD flow
def test_comment_crud_flow(client):
    """Test complete CRUD flow for comments"""
    # Create task
    task = create_task(client)

    # Create comment
    payload = {"author": "Alice", "content": "This is a comment"}
    rv = client.post(f"/api/tasks/{task['id']}/comments", 
                     data=json.dumps(payload), 
                     content_type="application/json")
    assert rv.status_code == 201
    comment = rv.get_json()
    assert comment["author"] == "Alice"
    assert comment["content"] == "This is a comment"
    cid = comment["id"]

    # List comments
    rv = client.get(f"/api/tasks/{task['id']}/comments")
    assert rv.status_code == 200
    comments = rv.get_json()
    assert any(c["id"] == cid for c in comments)

    # Get specific comment
    rv = client.get(f"/api/tasks/{task['id']}/comments/{cid}")
    assert rv.status_code == 200
    c2 = rv.get_json()
    assert c2["id"] == cid

    # Update comment
    rv = client.put(f"/api/tasks/{task['id']}/comments/{cid}",
                    data=json.dumps({"content": "Updated content"}),
                    content_type="application/json")
    assert rv.status_code == 200
    updated = rv.get_json()
    assert updated["content"] == "Updated content"

    # Delete comment
    rv = client.delete(f"/api/tasks/{task['id']}/comments/{cid}")
    assert rv.status_code == 200
    rv = client.get(f"/api/tasks/{task['id']}/comments/{cid}")
    assert rv.status_code == 404

# Test edge cases
def test_comment_isolation_between_tasks(client):
    """Test that comments are isolated per task"""
    task1 = create_task(client, "Task 1")
    task2 = create_task(client, "Task 2")
    
    comment1 = create_comment(client, task1["id"], "Alice", "Comment 1")
    comment2 = create_comment(client, task2["id"], "Bob", "Comment 2")
    
    # Task1 should only see its comment
    rv = client.get(f"/api/tasks/{task1['id']}/comments")
    comments = rv.get_json()
    assert len(comments) == 1
    assert comments[0]["id"] == comment1["id"]
    
    # Task2 should only see its comment
    rv = client.get(f"/api/tasks/{task2['id']}/comments")
    comments = rv.get_json()
    assert len(comments) == 1
    assert comments[0]["id"] == comment2["id"]


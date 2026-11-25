import os
import tempfile
import pytest
import database
from app import create_app

@pytest.fixture
def app_and_db():
    """Create a temporary database and configured test Flask application."""
    db_fd, db_path = tempfile.mkstemp(suffix='.db')
    os.close(db_fd)

    app = create_app({'TESTING': True, 'DATABASE_PATH': db_path})
    client = app.test_client()

    yield client, db_path

    if os.path.exists(db_path):
        os.remove(db_path)

def test_database_crud(app_and_db):
    """Test raw SQLite CRUD functions in database.py."""
    _, db_path = app_and_db

    # Test Create
    task_id = database.create_task(
        title="Test Task 1",
        description="First description",
        priority="High",
        status="Pending",
        due_date="2026-12-01",
        db_path=db_path
    )
    assert task_id is not None
    assert task_id > 0

    # Test Read
    task = database.get_task_by_id(task_id, db_path=db_path)
    assert task is not None
    assert task['title'] == "Test Task 1"
    assert task['priority'] == "High"
    assert task['status'] == "Pending"

    # Test Update Details
    updated = database.update_task(
        task_id=task_id,
        title="Updated Task 1",
        description="Updated description",
        priority="Medium",
        status="In Progress",
        due_date="2026-12-05",
        db_path=db_path
    )
    assert updated is True
    task_after = database.get_task_by_id(task_id, db_path=db_path)
    assert task_after['title'] == "Updated Task 1"
    assert task_after['status'] == "In Progress"
    assert task_after['priority'] == "Medium"

    # Test Update Status
    status_updated = database.update_task_status(task_id, "Completed", db_path=db_path)
    assert status_updated is True
    task_done = database.get_task_by_id(task_id, db_path=db_path)
    assert task_done['status'] == "Completed"

    # Test Stats
    stats = database.get_task_stats(db_path=db_path)
    assert stats['total'] == 1
    assert stats['completed'] == 1
    assert stats['pending'] == 0

    # Test Delete
    deleted = database.delete_task(task_id, db_path=db_path)
    assert deleted is True
    assert database.get_task_by_id(task_id, db_path=db_path) is None

def test_homepage_route(app_and_db):
    """Test GET / returns 200 and loads homepage."""
    client, _ = app_and_db
    response = client.get('/')
    assert response.status_code == 200
    assert b'TaskFlow' in response.data
    assert b'Total Tasks' in response.data

def test_add_task_form_route(app_and_db):
    """Test POST /tasks/new via form data."""
    client, db_path = app_and_db
    response = client.post('/tasks/new', data={
        'title': 'Learn Flask DevOps',
        'description': 'Docker, Jenkins, Terraform',
        'priority': 'High',
        'status': 'Pending',
        'due_date': '2026-12-10'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Task added successfully' in response.data
    assert b'Learn Flask DevOps' in response.data

    tasks = database.get_all_tasks(db_path=db_path)
    assert len(tasks) == 1
    assert tasks[0]['title'] == 'Learn Flask DevOps'

def test_add_task_empty_title_validation(app_and_db):
    """Test adding a task with an empty title fails validation."""
    client, _ = app_and_db
    response = client.post('/tasks/new', data={
        'title': '   ',
        'description': 'No title given'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Task title is required' in response.data

def test_edit_task_route(app_and_db):
    """Test GET and POST /tasks/<id>/edit."""
    client, db_path = app_and_db
    task_id = database.create_task('Initial Title', 'Initial Desc', db_path=db_path)

    # GET edit page
    get_res = client.get(f'/tasks/{task_id}/edit')
    assert get_res.status_code == 200
    assert b'Initial Title' in get_res.data

    # POST edit
    post_res = client.post(f'/tasks/{task_id}/edit', data={
        'title': 'Modified Title',
        'description': 'Modified Desc',
        'priority': 'Low',
        'status': 'Completed',
        'due_date': '2026-12-25'
    }, follow_redirects=True)

    assert post_res.status_code == 200
    assert b'Task updated successfully' in post_res.data
    assert b'Modified Title' in post_res.data

    updated_task = database.get_task_by_id(task_id, db_path=db_path)
    assert updated_task['title'] == 'Modified Title'
    assert updated_task['status'] == 'Completed'

def test_update_status_route(app_and_db):
    """Test POST /tasks/<id>/status."""
    client, db_path = app_and_db
    task_id = database.create_task('Status Check', db_path=db_path)

    response = client.post(f'/tasks/{task_id}/status', data={
        'status': 'Completed'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Task marked as Completed' in response.data

    task = database.get_task_by_id(task_id, db_path=db_path)
    assert task['status'] == 'Completed'

def test_delete_task_route(app_and_db):
    """Test POST /tasks/<id>/delete."""
    client, db_path = app_and_db
    task_id = database.create_task('To Be Deleted', db_path=db_path)

    response = client.post(f'/tasks/{task_id}/delete', follow_redirects=True)
    assert response.status_code == 200
    assert b'Task deleted successfully' in response.data

    assert database.get_task_by_id(task_id, db_path=db_path) is None

def test_health_check_endpoint(app_and_db):
    """Test GET /health returns 200 and healthy JSON."""
    client, _ = app_and_db
    response = client.get('/health')
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data['status'] == 'healthy'
    assert json_data['service'] == 'technova-task-manager'

def test_api_tasks_endpoints(app_and_db):
    """Test REST API /api/tasks endpoints."""
    client, db_path = app_and_db
    t1 = database.create_task('API Task 1', priority='High', status='Pending', db_path=db_path)
    t2 = database.create_task('API Task 2', priority='Low', status='Completed', db_path=db_path)

    # GET /api/tasks
    res = client.get('/api/tasks')
    assert res.status_code == 200
    data = res.get_json()
    assert data['count'] == 2

    # GET /api/tasks/<id>
    single_res = client.get(f'/api/tasks/{t1}')
    assert single_res.status_code == 200
    single_data = single_res.get_json()
    assert single_data['task']['title'] == 'API Task 1'

def test_filtering_and_searching(app_and_db):
    """Test search, status, and priority query filters."""
    client, db_path = app_and_db
    database.create_task('Write Documentation', 'Write setup guide', priority='High', status='Pending', db_path=db_path)
    database.create_task('Deploy Docker', 'Create docker-compose', priority='Medium', status='In Progress', db_path=db_path)
    database.create_task('Run Tests', 'Execute pytest suite', priority='Low', status='Completed', db_path=db_path)

    # Search filter
    search_res = client.get('/?search=Documentation')
    assert b'Write Documentation' in search_res.data
    assert b'Deploy Docker' not in search_res.data

    # Status filter
    pending_res = client.get('/?status=Pending')
    assert b'Write Documentation' in pending_res.data
    assert b'Run Tests' not in pending_res.data

    # Priority filter
    high_res = client.get('/?priority=High')
    assert b'Write Documentation' in high_res.data
    assert b'Deploy Docker' not in high_res.data

def test_invalid_status_and_nonexistent_task(app_and_db):
    """Test error handling for nonexistent task and invalid status."""
    client, _ = app_and_db

    # Non-existent task edit
    res_edit = client.get('/tasks/999/edit', follow_redirects=True)
    assert res_edit.status_code == 200
    assert b'Task not found' in res_edit.data

    # Non-existent task status update
    res_status = client.post('/tasks/999/status', data={'status': 'Completed'}, follow_redirects=True)
    assert res_status.status_code == 200
    assert b'Task not found' in res_status.data

    # Invalid status value
    res_invalid_status = client.post('/tasks/1/status', data={'status': 'UnknownStatus'}, follow_redirects=True)
    assert res_invalid_status.status_code == 200
    assert b'Invalid task status' in res_invalid_status.data

def test_json_api_creation_and_update(app_and_db):
    """Test creating and updating tasks using JSON payloads."""
    client, _ = app_and_db

    # Create via JSON
    post_res = client.post('/tasks/new', json={
        'title': 'JSON Task',
        'description': 'Created via JSON API',
        'priority': 'High',
        'status': 'Pending'
    })
    assert post_res.status_code == 201
    task_data = post_res.get_json()['task']
    task_id = task_data['id']

    # Update via JSON
    edit_res = client.post(f'/tasks/{task_id}/edit', json={
        'title': 'Updated JSON Task',
        'description': 'Updated via JSON API',
        'priority': 'Low',
        'status': 'Completed'
    })
    assert edit_res.status_code == 200
    assert edit_res.get_json()['task']['title'] == 'Updated JSON Task'

    # Status update via JSON
    status_res = client.post(f'/tasks/{task_id}/status', json={
        'status': 'In Progress'
    })
    assert status_res.status_code == 200
    assert status_res.get_json()['status'] == 'In Progress'

    # Delete via JSON
    del_res = client.post(f'/tasks/{task_id}/delete', headers={'Accept': 'application/json'})
    assert del_res.status_code == 200

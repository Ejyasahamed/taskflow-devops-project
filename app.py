import os
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import database

def create_app(test_config=None):
    """Application factory for Flask Task Manager."""
    app = Flask(__name__)
    app.secret_key = os.environ.get('SECRET_KEY', 'technova-task-manager-secret-key-2026')

    # Configure custom database path if provided
    if test_config and 'DATABASE_PATH' in test_config:
        os.environ['DATABASE_PATH'] = test_config['DATABASE_PATH']

    # Initialize the database
    with app.app_context():
        database.init_db()

    @app.route('/')
    def index():
        """Homepage: Displays task statistics and list of tasks with filters."""
        status_filter = request.args.get('status', 'All')
        priority_filter = request.args.get('priority', 'All')
        search_query = request.args.get('search', '').strip()
        sort_by = request.args.get('sort', 'id_desc')

        tasks = database.get_all_tasks(
            status=status_filter,
            priority=priority_filter,
            search=search_query,
            sort_by=sort_by
        )
        stats = database.get_task_stats()

        return render_template(
            'index.html',
            tasks=tasks,
            stats=stats,
            current_status=status_filter,
            current_priority=priority_filter,
            search_query=search_query,
            current_sort=sort_by
        )

    @app.route('/tasks/new', methods=['POST'])
    def add_task():
        """Add a new task."""
        # Handle both form and json requests
        if request.is_json:
            data = request.get_json() or {}
            title = data.get('title', '').strip()
            description = data.get('description', '').strip()
            priority = data.get('priority', 'Medium')
            status = data.get('status', 'Pending')
            due_date = data.get('due_date', '').strip()
        else:
            title = request.form.get('title', '').strip()
            description = request.form.get('description', '').strip()
            priority = request.form.get('priority', 'Medium')
            status = request.form.get('status', 'Pending')
            due_date = request.form.get('due_date', '').strip()

        if not title:
            if request.is_json:
                return jsonify({'error': 'Task title is required.'}), 400
            flash('Task title is required!', 'danger')
            return redirect(url_for('index'))

        task_id = database.create_task(
            title=title,
            description=description,
            priority=priority,
            status=status,
            due_date=due_date
        )

        if request.is_json:
            new_task = database.get_task_by_id(task_id)
            return jsonify({'message': 'Task created successfully', 'task': new_task}), 201

        flash('Task added successfully!', 'success')
        return redirect(url_for('index'))

    @app.route('/tasks/<int:task_id>/edit', methods=['GET', 'POST'])
    def edit_task(task_id):
        """View and edit task details."""
        task = database.get_task_by_id(task_id)
        if not task:
            if request.is_json or request.args.get('format') == 'json':
                return jsonify({'error': 'Task not found'}), 404
            flash('Task not found!', 'danger')
            return redirect(url_for('index'))

        if request.method == 'GET':
            if request.args.get('format') == 'json' or request.is_json:
                return jsonify(task)
            return render_template('edit_task.html', task=task)

        # POST method - update task
        if request.is_json:
            data = request.get_json() or {}
            title = data.get('title', '').strip()
            description = data.get('description', '').strip()
            priority = data.get('priority', task['priority'])
            status = data.get('status', task['status'])
            due_date = data.get('due_date', '').strip()
        else:
            title = request.form.get('title', '').strip()
            description = request.form.get('description', '').strip()
            priority = request.form.get('priority', 'Medium')
            status = request.form.get('status', 'Pending')
            due_date = request.form.get('due_date', '').strip()

        if not title:
            if request.is_json:
                return jsonify({'error': 'Task title cannot be empty.'}), 400
            flash('Task title cannot be empty!', 'danger')
            return redirect(url_for('edit_task', task_id=task_id))

        database.update_task(
            task_id=task_id,
            title=title,
            description=description,
            priority=priority,
            status=status,
            due_date=due_date
        )

        if request.is_json:
            updated = database.get_task_by_id(task_id)
            return jsonify({'message': 'Task updated successfully', 'task': updated})

        flash('Task updated successfully!', 'success')
        return redirect(url_for('index'))

    @app.route('/tasks/<int:task_id>/status', methods=['POST'])
    def update_status(task_id):
        """Update only the status of a task."""
        if request.is_json:
            data = request.get_json() or {}
            new_status = data.get('status')
        else:
            new_status = request.form.get('status')

        valid_statuses = ['Pending', 'In Progress', 'Completed']
        if new_status not in valid_statuses:
            if request.is_json:
                return jsonify({'error': 'Invalid status'}), 400
            flash('Invalid task status!', 'danger')
            return redirect(url_for('index'))

        success = database.update_task_status(task_id, new_status)
        if not success:
            if request.is_json:
                return jsonify({'error': 'Task not found'}), 404
            flash('Task not found!', 'danger')
            return redirect(url_for('index'))

        if request.is_json:
            return jsonify({'message': 'Status updated successfully', 'status': new_status})

        flash(f'Task marked as {new_status}!', 'info')
        return redirect(request.referrer or url_for('index'))

    @app.route('/tasks/<int:task_id>/delete', methods=['POST'])
    def delete_task(task_id):
        """Delete a task."""
        task = database.get_task_by_id(task_id)
        is_json_request = request.is_json or request.headers.get('Accept') == 'application/json'
        if not task:
            if is_json_request:
                return jsonify({'error': 'Task not found'}), 404
            flash('Task not found!', 'danger')
            return redirect(url_for('index'))

        database.delete_task(task_id)

        if is_json_request:
            return jsonify({'message': 'Task deleted successfully', 'task_id': task_id})

        flash('Task deleted successfully!', 'warning')
        return redirect(url_for('index'))

    # API Endpoints
    @app.route('/api/tasks', methods=['GET'])
    def api_get_tasks():
        """API: Retrieve all tasks with optional filters."""
        status_filter = request.args.get('status')
        priority_filter = request.args.get('priority')
        search_query = request.args.get('search')
        sort_by = request.args.get('sort', 'id_desc')

        tasks = database.get_all_tasks(
            status=status_filter,
            priority=priority_filter,
            search=search_query,
            sort_by=sort_by
        )
        return jsonify({'tasks': tasks, 'count': len(tasks)})

    @app.route('/api/tasks/<int:task_id>', methods=['GET'])
    def api_get_task(task_id):
        """API: Retrieve a single task by ID."""
        task = database.get_task_by_id(task_id)
        if not task:
            return jsonify({'error': 'Task not found'}), 404
        return jsonify({'task': task})

    @app.route('/health', methods=['GET'])
    def health_check():
        """Health check endpoint for container and deployment monitoring."""
        stats = database.get_task_stats()
        return jsonify({
            'status': 'healthy',
            'service': 'technova-task-manager',
            'database': 'connected',
            'total_tasks': stats['total']
        }), 200

    return app

app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'false').lower() in ('true', '1', 'yes')
    print(f"Starting TechNova Task Manager on port {port}...")
    app.run(host='0.0.0.0', port=port, debug=debug)

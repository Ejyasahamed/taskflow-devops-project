// TaskFlow Interactive Client Scripts

document.addEventListener('DOMContentLoaded', function () {
    // Edit Task Modal Trigger
    const editButtons = document.querySelectorAll('.edit-task-btn');
    const editModalEl = document.getElementById('editTaskModal');
    const editForm = document.getElementById('editTaskForm');
    const editTitle = document.getElementById('editTitle');
    const editDescription = document.getElementById('editDescription');
    const editPriority = document.getElementById('editPriority');
    const editStatus = document.getElementById('editStatus');
    const editDueDate = document.getElementById('editDueDate');

    if (editButtons.length > 0 && editModalEl) {
        const editModal = new bootstrap.Modal(editModalEl);

        editButtons.forEach(button => {
            button.addEventListener('click', function () {
                const id = this.getAttribute('data-id');
                const title = this.getAttribute('data-title');
                const description = this.getAttribute('data-description');
                const priority = this.getAttribute('data-priority');
                const status = this.getAttribute('data-status');
                const dueDate = this.getAttribute('data-due-date');

                editForm.action = `/tasks/${id}/edit`;
                editTitle.value = title;
                editDescription.value = description || '';
                editPriority.value = priority || 'Medium';
                editStatus.value = status || 'Pending';
                editDueDate.value = dueDate || '';

                editModal.show();
            });
        });
    }

    // Delete Task Confirmation Modal Trigger
    const deleteButtons = document.querySelectorAll('.delete-task-btn');
    const deleteModalEl = document.getElementById('deleteConfirmModal');
    const deleteTaskForm = document.getElementById('deleteTaskForm');
    const deleteTaskTitle = document.getElementById('deleteTaskTitle');

    if (deleteButtons.length > 0 && deleteModalEl) {
        const deleteModal = new bootstrap.Modal(deleteModalEl);

        deleteButtons.forEach(button => {
            button.addEventListener('click', function () {
                const id = this.getAttribute('data-id');
                const title = this.getAttribute('data-title');

                deleteTaskForm.action = `/tasks/${id}/delete`;
                deleteTaskTitle.textContent = `"${title}" (ID: #${id})`;

                deleteModal.show();
            });
        });
    }

    // Auto-dismiss alerts after 4 seconds
    const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            if (bsAlert) {
                bsAlert.close();
            }
        }, 4000);
    });
});

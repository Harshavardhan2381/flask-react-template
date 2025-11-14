import React, { useState, useEffect } from 'react';
import { Task, TaskFormData } from '../types';
import './TaskForm.css';

interface TaskFormProps {
  task: Task | null;
  onSubmit: (data: TaskFormData) => Promise<void>;
  onCancel: () => void;
}

const TaskForm: React.FC<TaskFormProps> = ({ task, onSubmit, onCancel }) => {
  const [title, setTitle] = useState<string>('');
  const [description, setDescription] = useState<string>('');
  const [submitting, setSubmitting] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (task) {
      setTitle(task.title);
      setDescription(task.description || '');
    } else {
      setTitle('');
      setDescription('');
    }
  }, [task]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!title.trim()) {
      setError('Title is required');
      return;
    }

    setSubmitting(true);
    setError(null);

    try {
      await onSubmit({
        title: title.trim(),
        description: description.trim() || null,
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to save task');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="TaskForm-container">
      <form className="TaskForm" onSubmit={handleSubmit}>
        <h3 className="TaskForm-title">
          {task ? 'Edit Task' : 'Create New Task'}
        </h3>

        {error && (
          <div className="TaskForm-error" role="alert">
            {error}
          </div>
        )}

        <div className="TaskForm-field">
          <label htmlFor="title" className="TaskForm-label">
            Title <span className="TaskForm-required">*</span>
          </label>
          <input
            id="title"
            type="text"
            className="TaskForm-input"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Enter task title"
            required
            disabled={submitting}
            autoFocus
          />
        </div>

        <div className="TaskForm-field">
          <label htmlFor="description" className="TaskForm-label">
            Description
          </label>
          <textarea
            id="description"
            className="TaskForm-textarea"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Enter task description (optional)"
            rows={4}
            disabled={submitting}
          />
        </div>

        <div className="TaskForm-actions">
          <button
            type="button"
            className="TaskForm-button TaskForm-button-cancel"
            onClick={onCancel}
            disabled={submitting}
          >
            Cancel
          </button>
          <button
            type="submit"
            className="TaskForm-button TaskForm-button-submit"
            disabled={submitting || !title.trim()}
          >
            {submitting ? 'Saving...' : task ? 'Update Task' : 'Create Task'}
          </button>
        </div>
      </form>
    </div>
  );
};

export default TaskForm;

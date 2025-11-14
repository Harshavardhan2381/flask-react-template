import React from 'react';
import { Task } from '../types';
import './TaskList.css';

interface TaskListProps {
  tasks: Task[];
  onEdit: (task: Task) => void;
  onDelete: (id: number) => void;
}

const TaskList: React.FC<TaskListProps> = ({ tasks, onEdit, onDelete }) => {
  if (tasks.length === 0) {
    return (
      <div className="TaskList-empty">
        <p>No tasks yet. Create your first task to get started!</p>
      </div>
    );
  }

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  return (
    <div className="TaskList">
      {tasks.map(task => (
        <div key={task.id} className="TaskList-item">
          <div className="TaskList-item-content">
            <h3 className="TaskList-item-title">{task.title}</h3>
            {task.description && (
              <p className="TaskList-item-description">{task.description}</p>
            )}
            <p className="TaskList-item-date">
              Created: {formatDate(task.created_at)}
            </p>
          </div>
          <div className="TaskList-item-actions">
            <button
              className="TaskList-button TaskList-button-edit"
              onClick={() => onEdit(task)}
              aria-label={`Edit task: ${task.title}`}
            >
              Edit
            </button>
            <button
              className="TaskList-button TaskList-button-delete"
              onClick={() => onDelete(task.id)}
              aria-label={`Delete task: ${task.title}`}
            >
              Delete
            </button>
          </div>
        </div>
      ))}
    </div>
  );
};

export default TaskList;

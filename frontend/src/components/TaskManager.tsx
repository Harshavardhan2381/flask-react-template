import React, { useState, useEffect } from 'react';
import { Task, TaskFormData } from '../types';
import { apiService } from '../services/api';
import TaskList from './TaskList';
import TaskForm from './TaskForm';
import './TaskManager.css';

const TaskManager: React.FC = () => {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [editingTask, setEditingTask] = useState<Task | null>(null);
  const [showForm, setShowForm] = useState<boolean>(false);

  useEffect(() => {
    loadTasks();
  }, []);

  const loadTasks = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await apiService.getTasks();
      setTasks(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load tasks');
    } finally {
      setLoading(false);
    }
  };

  const handleCreateTask = async (formData: TaskFormData) => {
    try {
      setError(null);
      const newTask = await apiService.createTask(formData);
      setTasks([newTask, ...tasks]);
      setShowForm(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create task');
      throw err;
    }
  };

  const handleUpdateTask = async (id: number, formData: TaskFormData) => {
    try {
      setError(null);
      const updatedTask = await apiService.updateTask(id, formData);
      setTasks(tasks.map(task => task.id === id ? updatedTask : task));
      setEditingTask(null);
      setShowForm(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to update task');
      throw err;
    }
  };

  const handleDeleteTask = async (id: number) => {
    if (!window.confirm('Are you sure you want to delete this task?')) {
      return;
    }

    try {
      setError(null);
      await apiService.deleteTask(id);
      setTasks(tasks.filter(task => task.id !== id));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to delete task');
    }
  };

  const handleEditClick = (task: Task) => {
    setEditingTask(task);
    setShowForm(true);
  };

  const handleCancelEdit = () => {
    setEditingTask(null);
    setShowForm(false);
  };

  const handleNewTaskClick = () => {
    setEditingTask(null);
    setShowForm(true);
  };

  if (loading) {
    return (
      <div className="TaskManager-loading">
        <div className="spinner"></div>
        <p>Loading tasks...</p>
      </div>
    );
  }

  return (
    <div className="TaskManager">
      {error && (
        <div className="TaskManager-error" role="alert">
          <strong>Error:</strong> {error}
          <button onClick={() => setError(null)} aria-label="Dismiss error">×</button>
        </div>
      )}

      <div className="TaskManager-header">
        <h2>Tasks</h2>
        {!showForm && (
          <button
            className="TaskManager-new-button"
            onClick={handleNewTaskClick}
          >
            + New Task
          </button>
        )}
      </div>

      {showForm && (
        <TaskForm
          task={editingTask}
          onSubmit={editingTask
            ? (data) => handleUpdateTask(editingTask.id, data)
            : handleCreateTask}
          onCancel={handleCancelEdit}
        />
      )}

      <TaskList
        tasks={tasks}
        onEdit={handleEditClick}
        onDelete={handleDeleteTask}
      />
    </div>
  );
};

export default TaskManager;

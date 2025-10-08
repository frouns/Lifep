import React, { useState, useEffect, useCallback } from 'react';
import * as api from '../services/api';

const TasksView = () => {
  const [tasks, setTasks] = useState([]);
  const [error, setError] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  const fetchTasks = useCallback(async () => {
    try {
      setIsLoading(true);
      setError(null);
      const response = await api.getTasks();
      // Sort tasks to show incomplete ones first
      const sortedTasks = response.data.sort((a, b) => {
        if (a.status === 'incomplete' && b.status === 'complete') return -1;
        if (a.status === 'complete' && b.status === 'incomplete') return 1;
        return 0;
      });
      setTasks(sortedTasks);
    } catch (err) {
      setError('Failed to fetch tasks.');
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchTasks();
  }, [fetchTasks]);

  const handleToggleStatus = async (task) => {
    const newStatus = task.status === 'incomplete' ? 'complete' : 'incomplete';
    try {
      setError(null);
      await api.updateTaskStatus(task.id, { status: newStatus });
      // Refresh the list to show the change
      fetchTasks();
    } catch (err) {
      setError(`Failed to update task: ${task.content}`);
      console.error(err);
    }
  };

  if (isLoading) {
    return <div>Loading tasks...</div>;
  }

  return (
    <div className="tasks-view">
      <h1>All Tasks</h1>
      {error && <p className="error">{error}</p>}
      <div className="task-list">
        {tasks.length === 0 ? (
          <p>No tasks found. Add tasks to your notes using `/todo`.</p>
        ) : (
          <ul>
            {tasks.map((task) => (
              <li
                key={task.id}
                className={`task-item ${task.status}`}
                onClick={() => handleToggleStatus(task)}
              >
                <span className="task-content">{task.content}</span>
                <span className="task-source">({task.source_note_title})</span>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
};

export default TasksView;
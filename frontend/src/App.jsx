import React, { useState, useCallback } from 'react';
import NoteList from './components/NoteList';
import NoteEditor from './components/NoteEditor';
import TasksView from './components/TasksView';
import * as api from './services/api';
import './App.css';

function App() {
  const [currentView, setCurrentView] = useState('editor'); // 'editor' or 'tasks'
  const [selectedNoteTitle, setSelectedNoteTitle] = useState(null);
  const [refreshKey, setRefreshKey] = useState(0);
  const [error, setError] = useState(null);

  const refreshNotes = () => {
    setRefreshKey((prevKey) => prevKey + 1);
  };

  const handleSelectNote = (title) => {
    setSelectedNoteTitle(title);
    setCurrentView('editor'); // Switch to editor view when a note is selected
  };

  const handleSelectDailyNote = useCallback(async () => {
    try {
      setError(null);
      const response = await api.getDailyNote();
      setSelectedNoteTitle(response.data.title);
      refreshNotes(); // Refresh list in case the daily note was just created
    } catch (err) {
      setError('Failed to fetch daily note.');
      console.error(err);
    }
  }, []);

  const handleNewNote = useCallback(async () => {
    const title = prompt("Enter a title for the new note:");
    if (title) {
      try {
        setError(null);
        await api.createNote({ title, content: "" });
        setSelectedNoteTitle(title);
        refreshNotes();
      } catch (err) {
        if (err.response && err.response.status === 409) {
          setError(`Note with title "${title}" already exists.`);
        } else {
          setError('Failed to create new note.');
        }
        console.error(err);
      }
    }
  }, []);

  const handleNoteSaved = () => {
    refreshNotes();
  };

  const handleNoteDeleted = () => {
    setSelectedNoteTitle(null);
    refreshNotes();
  };

  const handleSelectTasksView = () => {
    setCurrentView('tasks');
    setSelectedNoteTitle(null); // Deselect any note when switching to tasks view
  };

  return (
    <div className="app-container">
      <NoteList
        onSelectNote={handleSelectNote}
        onSelectDailyNote={handleSelectDailyNote}
        onNewNote={handleNewNote}
        onSelectTasksView={handleSelectTasksView}
        refreshKey={refreshKey}
      />
      <main className="main-content">
        {error && <p className="error app-error">{error}</p>}
        {currentView === 'editor' ? (
          <NoteEditor
            selectedNoteTitle={selectedNoteTitle}
            onNoteDeleted={handleNoteDeleted}
            onNoteSaved={handleNoteSaved}
            onNoteLinkClick={handleSelectNote}
          />
        ) : (
          <TasksView />
        )}
      </main>
    </div>
  );
}

export default App;
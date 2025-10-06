import React, { useState, useEffect, useCallback } from 'react';
import * as api from '../services/api';

const NoteEditor = ({ selectedNoteTitle, onNoteDeleted, onNoteSaved }) => {
  const [note, setNote] = useState(null);
  const [content, setContent] = useState('');
  const [error, setError] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    if (!selectedNoteTitle) {
      setNote(null);
      return;
    }

    const fetchNote = async () => {
      try {
        setIsLoading(true);
        setError(null);
        const response = await api.getNote(selectedNoteTitle);
        setNote(response.data);
        setContent(response.data.content);
      } catch (err) {
        setError('Failed to fetch note.');
        console.error(err);
      } finally {
        setIsLoading(false);
      }
    };

    fetchNote();
  }, [selectedNoteTitle]);

  const handleSave = async () => {
    if (!note) return;
    try {
      setError(null);
      await api.updateNote(note.title, content);
      onNoteSaved(); // Notify parent to refresh list or state
    } catch (err) {
      setError('Failed to save note.');
      console.error(err);
    }
  };

  const handleDelete = async () => {
    if (!note || !window.confirm(`Are you sure you want to delete "${note.title}"?`)) {
      return;
    }
    try {
      setError(null);
      await api.deleteNote(note.title);
      onNoteDeleted(); // Notify parent to clear selection and refresh
    } catch (err) {
      setError('Failed to delete note.');
      console.error(err);
    }
  };

  if (isLoading) {
    return <div>Loading...</div>;
  }

  if (!note) {
    return <div className="note-editor-placeholder">Select a note to view or create a new one.</div>;
  }

  return (
    <div className="note-editor">
      {error && <p className="error">{error}</p>}
      <div className="note-editor-header">
        <h1>{note.title}</h1>
        <div>
          <button onClick={handleSave}>Save</button>
          <button onClick={handleDelete} className="delete-button">Delete</button>
        </div>
      </div>
      <textarea
        value={content}
        onChange={(e) => setContent(e.target.value)}
        placeholder="Start writing..."
      />
    </div>
  );
};

export default NoteEditor;
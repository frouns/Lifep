import React, { useState, useEffect } from 'react';
import * as api from '../services/api';
import { parseContent } from '../utils/contentParser';

const NoteEditor = ({ selectedNoteTitle, onNoteDeleted, onNoteSaved, onNoteLinkClick }) => {
  const [note, setNote] = useState(null);
  const [content, setContent] = useState('');
  const [isEditing, setIsEditing] = useState(false);
  const [error, setError] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    if (!selectedNoteTitle) {
      setNote(null);
      setIsEditing(false);
      return;
    }

    const fetchNote = async () => {
      try {
        setIsLoading(true);
        setError(null);
        const response = await api.getNote(selectedNoteTitle);
        setNote(response.data);
        setContent(response.data.content);
        setIsEditing(false); // Default to view mode on new note selection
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
      setIsEditing(false); // Switch back to view mode after saving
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
          {isEditing ? (
            <button onClick={handleSave}>Save</button>
          ) : (
            <button onClick={() => setIsEditing(true)}>Edit</button>
          )}
          <button onClick={handleDelete} className="delete-button">Delete</button>
        </div>
      </div>
      {isEditing ? (
        <textarea
          value={content}
          onChange={(e) => setContent(e.target.value)}
          placeholder="Start writing..."
          className="note-textarea"
        />
      ) : (
        <div className="note-content-view">
          {content.split('\n').map((line, index) => (
            <p key={index}>
              {line ? parseContent(line, onNoteLinkClick) : '\u00A0'}
            </p>
          ))}
        </div>
      )}
    </div>
  );
};

export default NoteEditor;
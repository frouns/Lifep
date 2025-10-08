import React, { useState, useEffect } from 'react';
import * as api from '../services/api';

const NoteList = ({ onSelectNote, onSelectDailyNote, onNewNote, onSelectTasksView, refreshKey }) => {
  const [notes, setNotes] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchNotes = async () => {
      try {
        setError(null);
        const response = await api.getNotes();
        setNotes(response.data);
      } catch (err) {
        setError('Failed to fetch notes.');
        console.error(err);
      }
    };
    fetchNotes();
  }, [refreshKey]);

  return (
    <div className="note-list-sidebar">
      <h2>Notes</h2>
      {error && <p className="error">{error}</p>}
      <button onClick={onSelectDailyNote}>Daily Note</button>
      <button onClick={onSelectTasksView}>All Tasks</button>
      <button onClick={onNewNote}>New Note</button>
      <ul>
        {notes.map((note) => (
          <li key={note.title} onClick={() => onSelectNote(note.title)}>
            {note.title}
          </li>
        ))}
      </ul>
    </div>
  );
};

export default NoteList;
from fastapi import FastAPI, HTTPException
from typing import List
from .models import KnowledgeBase, Note
from . import schemas

app = FastAPI(title="LIFE API", version="0.1.0")
kb = KnowledgeBase()

@app.post("/notes", response_model=schemas.NoteInDB, status_code=201)
def create_note(note: schemas.NoteCreate):
    """
    Create a new note.
    """
    if kb.get_note(note.title):
        raise HTTPException(status_code=409, detail=f"Note with title '{note.title}' already exists.")

    new_note = Note(title=note.title, content=note.content)
    kb.add_note(new_note)
    return new_note

@app.get("/notes", response_model=List[schemas.NoteInDB])
def get_all_notes():
    """
    Retrieve all notes.
    """
    return kb.get_all_notes()

@app.get("/notes/daily", response_model=schemas.NoteInDB)
def get_daily_note():
    """
    Get or create the daily note for today.
    """
    return kb.get_or_create_daily_note()

@app.get("/notes/{title}", response_model=schemas.NoteInDB)
def get_note(title: str):
    """
    Retrieve a single note by its title.
    """
    note = kb.get_note(title)
    if not note:
        raise HTTPException(status_code=404, detail=f"Note with title '{title}' not found.")
    return note

@app.put("/notes/{title}", response_model=schemas.NoteInDB)
def update_note(title: str, note_update: schemas.NoteUpdate):
    """
    Update a note's content.
    """
    try:
        kb.update_note(title, note_update.content)
        updated_note = kb.get_note(title)
        return updated_note
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.delete("/notes/{title}", status_code=204)
def delete_note(title: str):
    """
    Delete a note by its title.
    """
    try:
        kb.delete_note(title)
        return
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.get("/notes/{title}/backlinks", response_model=List[str])
def get_note_backlinks(title: str):
    """
    Get all backlinks for a given note.
    """
    if not kb.get_note(title):
        raise HTTPException(status_code=404, detail=f"Note with title '{title}' not found.")
    return kb.get_backlinks(title)

@app.get("/tasks", response_model=List[schemas.Task])
def get_all_tasks():
    """
    Retrieve all tasks from all notes.
    """
    return kb.get_all_tasks()

@app.put("/tasks/{task_id}", response_model=schemas.Task)
def update_task_status(task_id: str, task_update: schemas.TaskUpdate):
    """
    Update a task's status (e.g., "complete" or "incomplete").
    """
    updated_task = kb.update_task_status(task_id, task_update.status)
    if not updated_task:
        raise HTTPException(status_code=404, detail=f"Task with ID '{task_id}' not found or update failed.")
    return updated_task
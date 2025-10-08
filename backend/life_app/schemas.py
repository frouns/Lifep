from pydantic import BaseModel
import datetime
from typing import Optional

class NoteBase(BaseModel):
    title: str
    content: str

class NoteCreate(NoteBase):
    pass

class NoteUpdate(BaseModel):
    content: str

class NoteInDB(NoteBase):
    created_at: datetime.datetime
    updated_at: datetime.datetime

    class Config:
        from_attributes = True # Pydantic v2 alias for orm_mode

class Task(BaseModel):
    id: str
    content: str
    status: str  # e.g., "incomplete", "complete"
    source_note_title: str

class TaskUpdate(BaseModel):
    status: str # "complete" or "incomplete"
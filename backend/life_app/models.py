import datetime
import re
import hashlib
from typing import Dict, List, Optional
from .schemas import Task

class Note:
    def __init__(self, title: str, content: str, created_at: Optional[datetime.datetime] = None, updated_at: Optional[datetime.datetime] = None):
        self.title = title
        self.content = content
        self.created_at = created_at or datetime.datetime.now()
        self.updated_at = updated_at or datetime.datetime.now()

    def __repr__(self):
        return f"Note(title='{self.title}')"

class KnowledgeBase:
    def __init__(self):
        self._notes: Dict[str, Note] = {}
        self.backlinks: Dict[str, List[str]] = {}
        self._tasks: Dict[str, Task] = {}

    def add_note(self, note: Note):
        if note.title in self._notes:
            raise ValueError(f"Note with title '{note.title}' already exists.")
        self._notes[note.title] = note
        self._update_backlinks(note)
        self._update_tasks_from_note(note)

    def get_note(self, title: str) -> Optional[Note]:
        return self._notes.get(title)

    def update_note(self, title: str, new_content: str):
        note = self.get_note(title)
        if not note:
            raise ValueError(f"Note with title '{title}' not found.")
        note.content = new_content
        note.updated_at = datetime.datetime.now()
        self._update_backlinks(note)
        self._update_tasks_from_note(note)

    def delete_note(self, title: str):
        if title not in self._notes:
            raise ValueError(f"Note with title '{title}' not found.")
        note = self._notes[title]
        del self._notes[title]
        # Clean up backlinks
        for link in self.get_wiki_links(note.content):
            if link in self.backlinks and title in self.backlinks[link]:
                self.backlinks[link].remove(title)
            if link in self.backlinks and not self.backlinks[link]:
                del self.backlinks[link]
        # Clean up tasks from the deleted note
        tasks_to_remove = [task_id for task_id, task in self._tasks.items() if task.source_note_title == title]
        for task_id in tasks_to_remove:
            del self._tasks[task_id]

    def get_all_notes(self) -> List[Note]:
        return list(self._notes.values())

    def get_daily_note_title(self, date: Optional[datetime.date] = None) -> str:
        if date is None:
            date = datetime.date.today()
        return date.strftime("%Y-%m-%d")

    def get_or_create_daily_note(self, date: Optional[datetime.date] = None) -> Note:
        title = self.get_daily_note_title(date)
        note = self.get_note(title)
        if not note:
            note = Note(title=title, content=f"# {title}\n\n")
            self.add_note(note)
        return note

    @staticmethod
    def get_wiki_links(content: str) -> List[str]:
        return re.findall(r"\[\[(.*?)\]\]", content)

    def _update_backlinks(self, note: Note):
        # First, remove old backlinks originating from this note
        for linked_note_title, linking_notes in self.backlinks.items():
            if note.title in linking_notes:
                linking_notes.remove(note.title)

        # Then, add new backlinks
        links = self.get_wiki_links(note.content)
        for link in links:
            if link not in self.backlinks:
                self.backlinks[link] = []
            if note.title not in self.backlinks[link]:
                self.backlinks[link].append(note.title)

    def get_backlinks(self, title: str) -> List[str]:
        return self.backlinks.get(title, [])

    def _generate_task_id(self, note_title: str, task_content: str) -> str:
        """Generates a deterministic ID for a task."""
        return hashlib.sha1(f"{note_title}:{task_content}".encode()).hexdigest()

    def _update_tasks_from_note(self, note: Note):
        """Parse and update tasks from a single note, including both /todo and /done."""
        # First, remove all tasks associated with this note to handle deletions or content changes
        tasks_to_remove = [task_id for task_id, task in self._tasks.items() if task.source_note_title == note.title]
        for task_id in tasks_to_remove:
            del self._tasks[task_id]

        # Parse incomplete tasks
        for content in re.findall(r"/todo\s+(.*)", note.content):
            task_id = self._generate_task_id(note.title, content)
            self._tasks[task_id] = Task(id=task_id, content=content, status="incomplete", source_note_title=note.title)

        # Parse complete tasks
        for content in re.findall(r"/done\s+(.*)", note.content):
            task_id = self._generate_task_id(note.title, content)
            self._tasks[task_id] = Task(id=task_id, content=content, status="complete", source_note_title=note.title)

    def get_all_tasks(self) -> List[Task]:
        """Retrieve all tasks from all notes."""
        return list(self._tasks.values())

    def update_task_status(self, task_id: str, new_status: str) -> Optional[Task]:
        """Updates the status of a task and its corresponding line in the source note."""
        task = self._tasks.get(task_id)
        if not task:
            return None

        note = self.get_note(task.source_note_title)
        if not note:
            del self._tasks[task_id]  # Orphaned task
            return None

        # Determine current and new line formats
        old_line_text = f"{task.content}"
        if task.status == "incomplete":
            old_line_prefix = "/todo"
        elif task.status == "complete":
            old_line_prefix = "/done"
        else:
            return None  # Should not happen

        if new_status == "complete":
            new_line_prefix = "/done"
        elif new_status == "incomplete":
            new_line_prefix = "/todo"
        else:
            return None  # Unsupported status

        old_line = f"{old_line_prefix} {old_line_text}"
        new_line = f"{new_line_prefix} {old_line_text}"

        # Update the note content if the old line exists
        if old_line in note.content:
            note.content = note.content.replace(old_line, new_line, 1)
            note.updated_at = datetime.datetime.now()

            # Update the task status in our in-memory store
            task.status = new_status

            return task

        return None
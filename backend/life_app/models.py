import datetime
import re
from typing import Dict, List, Optional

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

    def add_note(self, note: Note):
        if note.title in self._notes:
            raise ValueError(f"Note with title '{note.title}' already exists.")
        self._notes[note.title] = note
        self._update_backlinks(note)

    def get_note(self, title: str) -> Optional[Note]:
        return self._notes.get(title)

    def update_note(self, title: str, new_content: str):
        note = self.get_note(title)
        if not note:
            raise ValueError(f"Note with title '{title}' not found.")
        note.content = new_content
        note.updated_at = datetime.datetime.now()
        self._update_backlinks(note)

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
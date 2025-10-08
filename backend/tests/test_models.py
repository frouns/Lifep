import unittest
import datetime
from life_app.models import Note, KnowledgeBase

class TestModels(unittest.TestCase):

    def setUp(self):
        self.kb = KnowledgeBase()

    def test_create_note(self):
        note = Note(title="Test Note", content="This is a test.")
        self.assertEqual(note.title, "Test Note")
        self.assertEqual(note.content, "This is a test.")
        self.assertIsInstance(note.created_at, datetime.datetime)
        self.assertIsInstance(note.updated_at, datetime.datetime)

    def test_add_and_get_note(self):
        note = Note(title="Test Note", content="This is a test.")
        self.kb.add_note(note)
        retrieved_note = self.kb.get_note("Test Note")
        self.assertIsNotNone(retrieved_note)
        self.assertEqual(retrieved_note.title, "Test Note")

    def test_add_duplicate_note_raises_error(self):
        note = Note(title="Duplicate", content="First one.")
        self.kb.add_note(note)
        with self.assertRaises(ValueError):
            self.kb.add_note(Note(title="Duplicate", content="Second one."))

    def test_update_note(self):
        note = Note(title="Update Me", content="Initial content.")
        self.kb.add_note(note)
        self.kb.update_note("Update Me", "Updated content.")
        updated_note = self.kb.get_note("Update Me")
        self.assertEqual(updated_note.content, "Updated content.")
        self.assertTrue(updated_note.updated_at > updated_note.created_at)

    def test_update_nonexistent_note_raises_error(self):
        with self.assertRaises(ValueError):
            self.kb.update_note("Nonexistent", "new content")

    def test_delete_note(self):
        note = Note(title="Delete Me", content="Some content.")
        self.kb.add_note(note)
        self.assertIsNotNone(self.kb.get_note("Delete Me"))
        self.kb.delete_note("Delete Me")
        self.assertIsNone(self.kb.get_note("Delete Me"))

    def test_delete_nonexistent_note_raises_error(self):
        with self.assertRaises(ValueError):
            self.kb.delete_note("Nonexistent")

    def test_get_all_notes(self):
        self.kb.add_note(Note(title="Note 1", content="..."))
        self.kb.add_note(Note(title="Note 2", content="..."))
        notes = self.kb.get_all_notes()
        self.assertEqual(len(notes), 2)
        self.assertEqual({note.title for note in notes}, {"Note 1", "Note 2"})

    def test_get_daily_note(self):
        today_title = datetime.date.today().strftime("%Y-%m-%d")
        daily_note = self.kb.get_or_create_daily_note()
        self.assertEqual(daily_note.title, today_title)
        # Check if it was added to the knowledge base
        self.assertIsNotNone(self.kb.get_note(today_title))

    def test_get_or_create_daily_note(self):
        yesterday = datetime.date.today() - datetime.timedelta(days=1)
        yesterday_title = yesterday.strftime("%Y-%m-%d")

        # First time, it creates the note
        note1 = self.kb.get_or_create_daily_note(date=yesterday)
        self.assertEqual(note1.title, yesterday_title)
        self.assertIn(f"# {yesterday_title}", note1.content)

        # Second time, it retrieves the same note
        note1.content = "Updated content"
        self.kb.update_note(yesterday_title, "Updated content")

        note2 = self.kb.get_or_create_daily_note(date=yesterday)
        self.assertIs(note1, note2)
        self.assertEqual(note2.content, "Updated content")

    def test_wikilinks_and_backlinks(self):
        note1 = Note(title="Note A", content="This links to [[Note B]].")
        note2 = Note(title="Note B", content="This links back to [[Note A]] and also to [[Note C]].")
        note3 = Note(title="Note C", content="No links here.")

        self.kb.add_note(note1)
        self.kb.add_note(note2)
        self.kb.add_note(note3)

        self.assertEqual(self.kb.get_backlinks("Note A"), ["Note B"])
        self.assertEqual(self.kb.get_backlinks("Note B"), ["Note A"])
        self.assertEqual(self.kb.get_backlinks("Note C"), ["Note B"])

    def test_update_note_updates_backlinks(self):
        note1 = Note(title="Source", content="Link to [[Target]].")
        note2 = Note(title="Target", content="")
        self.kb.add_note(note1)
        self.kb.add_note(note2)

        self.assertEqual(self.kb.get_backlinks("Target"), ["Source"])

        # Update note to remove link
        self.kb.update_note("Source", "No more links.")
        self.assertEqual(self.kb.get_backlinks("Target"), [])

        # Update note to add a new link
        self.kb.update_note("Source", "New link to [[Another Target]].")
        self.assertEqual(self.kb.get_backlinks("Target"), [])
        self.assertEqual(self.kb.get_backlinks("Another Target"), ["Source"])

    def test_delete_note_cleans_up_backlinks(self):
        note1 = Note(title="Linking Note", content="Link to [[Linked Note]].")
        note2 = Note(title="Linked Note", content="Some content.")
        self.kb.add_note(note1)
        self.kb.add_note(note2)

        self.assertEqual(self.kb.get_backlinks("Linked Note"), ["Linking Note"])

        self.kb.delete_note("Linking Note")

        self.assertEqual(self.kb.get_backlinks("Linked Note"), [])

    def test_task_parsing_from_note(self):
        note_content = """
        This is a test note.
        /todo This is a task.
        Some other text.
        /todo Another task to do.
        /done A completed task.
        """
        note = Note(title="Task Note", content=note_content)
        self.kb.add_note(note)

        tasks = self.kb.get_all_tasks()
        self.assertEqual(len(tasks), 3)

        incomplete_tasks = [t for t in tasks if t.status == 'incomplete']
        complete_tasks = [t for t in tasks if t.status == 'complete']

        self.assertEqual(len(incomplete_tasks), 2)
        self.assertEqual(len(complete_tasks), 1)
        self.assertEqual({t.content for t in incomplete_tasks}, {"This is a task.", "Another task to do."})
        self.assertEqual(complete_tasks[0].content, "A completed task.")

    def test_update_note_refreshes_tasks(self):
        note = Note(title="Task Note", content="/todo Old task.")
        self.kb.add_note(note)
        self.assertEqual(len(self.kb.get_all_tasks()), 1)

        self.kb.update_note("Task Note", "/todo New task.\n/todo Another new task.")
        tasks = self.kb.get_all_tasks()
        self.assertEqual(len(tasks), 2)
        self.assertEqual({t.content for t in tasks}, {"New task.", "Another new task."})

    def test_delete_note_removes_tasks(self):
        note1 = Note(title="Tasks Here", content="/todo task 1")
        note2 = Note(title="Other Tasks", content="/todo task 2")
        self.kb.add_note(note1)
        self.kb.add_note(note2)

        self.assertEqual(len(self.kb.get_all_tasks()), 2)

        self.kb.delete_note("Tasks Here")
        tasks = self.kb.get_all_tasks()
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0].source_note_title, "Other Tasks")

    def test_update_task_status(self):
        note = Note(title="Toggle Task Note", content="/todo A task to be toggled.")
        self.kb.add_note(note)

        tasks = self.kb.get_all_tasks()
        self.assertEqual(len(tasks), 1)
        task_id = tasks[0].id

        # Toggle to complete
        updated_task = self.kb.update_task_status(task_id, "complete")
        self.assertIsNotNone(updated_task)
        self.assertEqual(updated_task.status, "complete")

        # Verify note content was updated
        updated_note = self.kb.get_note("Toggle Task Note")
        self.assertIn("/done A task to be toggled.", updated_note.content)
        self.assertNotIn("/todo A task to be toggled.", updated_note.content)

        # Verify the task list is now aware of the 'done' task
        # The _update_tasks_from_note is not re-run on status toggle, so we need to check the task object itself
        self.assertEqual(self.kb._tasks[task_id].status, 'complete')

        # Toggle back to incomplete
        updated_task = self.kb.update_task_status(task_id, "incomplete")
        self.assertIsNotNone(updated_task)
        self.assertEqual(updated_task.status, "incomplete")

        # Verify note content was updated back
        updated_note = self.kb.get_note("Toggle Task Note")
        self.assertIn("/todo A task to be toggled.", updated_note.content)
        self.assertNotIn("/done A task to be toggled.", updated_note.content)

if __name__ == '__main__':
    unittest.main()
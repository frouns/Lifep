import unittest
from fastapi.testclient import TestClient
import sys
import os
import datetime

# Add the backend directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from life_app.main import app, kb

class TestApi(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)
        # Clear the knowledge base before each test
        kb._notes = {}
        kb.backlinks = {}

    def test_create_note(self):
        response = self.client.post("/notes", json={"title": "API Test Note", "content": "Content from API test."})
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data["title"], "API Test Note")
        self.assertEqual(data["content"], "Content from API test.")
        self.assertIn("created_at", data)
        self.assertIn("updated_at", data)

    def test_create_duplicate_note_fails(self):
        self.client.post("/notes", json={"title": "Duplicate", "content": "First."})
        response = self.client.post("/notes", json={"title": "Duplicate", "content": "Second."})
        self.assertEqual(response.status_code, 409)
        self.assertIn("already exists", response.json()["detail"])

    def test_get_all_notes(self):
        self.client.post("/notes", json={"title": "Note 1", "content": "..."})
        self.client.post("/notes", json={"title": "Note 2", "content": "..."})
        response = self.client.get("/notes")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data), 2)
        self.assertEqual({item['title'] for item in data}, {"Note 1", "Note 2"})

    def test_get_note_by_title(self):
        self.client.post("/notes", json={"title": "Get Me", "content": "I am here."})
        response = self.client.get("/notes/Get Me")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["title"], "Get Me")

    def test_get_nonexistent_note_fails(self):
        response = self.client.get("/notes/Nonexistent")
        self.assertEqual(response.status_code, 404)

    def test_update_note(self):
        self.client.post("/notes", json={"title": "Update Test", "content": "Original"})
        response = self.client.put("/notes/Update Test", json={"content": "Updated"})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["content"], "Updated")
        # Check if the note in the KB is actually updated
        updated_note = kb.get_note("Update Test")
        self.assertEqual(updated_note.content, "Updated")

    def test_update_nonexistent_note_fails(self):
        response = self.client.put("/notes/Nonexistent", json={"content": "Updated"})
        self.assertEqual(response.status_code, 404)

    def test_delete_note(self):
        self.client.post("/notes", json={"title": "Delete Test", "content": "..."})
        response = self.client.delete("/notes/Delete Test")
        self.assertEqual(response.status_code, 204)
        # Verify it's gone
        get_response = self.client.get("/notes/Delete Test")
        self.assertEqual(get_response.status_code, 404)

    def test_delete_nonexistent_note_fails(self):
        response = self.client.delete("/notes/Nonexistent")
        self.assertEqual(response.status_code, 404)

    def test_get_daily_note(self):
        response = self.client.get("/notes/daily")
        self.assertEqual(response.status_code, 200)
        today_title = datetime.date.today().strftime("%Y-%m-%d")
        data = response.json()
        self.assertEqual(data["title"], today_title)
        # Check if it was created in the KB
        self.assertIsNotNone(kb.get_note(today_title))

    def test_get_note_backlinks(self):
        self.client.post("/notes", json={"title": "Source Note", "content": "Link to [[Target Note]]"})
        self.client.post("/notes", json={"title": "Target Note", "content": "No links"})
        response = self.client.get("/notes/Target Note/backlinks")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data, ["Source Note"])

    def test_get_backlinks_for_nonexistent_note_fails(self):
        response = self.client.get("/notes/Nonexistent/backlinks")
        self.assertEqual(response.status_code, 404)

if __name__ == '__main__':
    unittest.main()
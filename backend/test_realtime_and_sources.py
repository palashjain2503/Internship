import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import Mock, patch

from flask import Flask
from flask_socketio import SocketIO

import agent
import live_realtime


class RealtimeAnswerTests(unittest.TestCase):
    def setUp(self):
        self.previous_db_path = live_realtime.DB_PATH
        self.previous_sessions = dict(live_realtime.ACTIVE_SESSIONS)
        self.temp_dir = tempfile.TemporaryDirectory()
        live_realtime.DB_PATH = str(Path(self.temp_dir.name) / "livecase.db")
        live_realtime.ACTIVE_SESSIONS.clear()
        live_realtime.init_live_tables()

        self.app = Flask(__name__)
        self.socketio = SocketIO(self.app, async_mode="threading")
        live_realtime.register_socket_handlers(self.socketio)
        self.session_id = "sess_test"
        live_realtime.create_session_memory(self.session_id, "Test session", "")
        self.teacher = self.socketio.test_client(self.app)
        self.student = self.socketio.test_client(self.app)
        self.teacher.emit("join_session", {
            "session_id": self.session_id,
            "user_id": "teacher_1",
            "name": "",
            "role": "teacher",
        })
        self.student.emit("join_session", {
            "session_id": self.session_id,
            "user_id": "student_1",
            "name": "Student One",
            "role": "student",
        })
        self.teacher.emit("teacher_new_question", {
            "session_id": self.session_id,
            "question_id": "q_test",
            "kind": "open",
            "prompt": "What is your response?",
        })

    def tearDown(self):
        self.teacher.disconnect()
        self.student.disconnect()
        live_realtime.DB_PATH = self.previous_db_path
        live_realtime.ACTIVE_SESSIONS.clear()
        live_realtime.ACTIVE_SESSIONS.update(self.previous_sessions)
        self.temp_dir.cleanup()

    def test_answer_is_acknowledged_and_saved_before_question_lock(self):
        answer = {
            "session_id": self.session_id,
            "question_id": "q_test",
            "user_id": "student_1",
            "answer": "A student response",
        }

        ack = self.student.emit("submit_answer", answer, callback=True)

        self.assertTrue(ack["ok"])
        submitted_events = [
            event for event in self.teacher.get_received()
            if event["name"] == "answer_submitted"
        ]
        self.assertEqual(len(submitted_events), 1)
        self.assertEqual(submitted_events[0]["args"][0]["answer"], "A student response")
        with closing(sqlite3.connect(live_realtime.DB_PATH)) as conn:
            rows = conn.execute(
                "SELECT student_id, answer_json FROM responses WHERE session_id=? AND question_id=?",
                (self.session_id, "q_test"),
            ).fetchall()
        self.assertEqual(rows, [("student_1", '"A student response"')])

        session = live_realtime.serialize_session(live_realtime.ACTIVE_SESSIONS[self.session_id])
        self.assertEqual(session["responses"]["q_test"][0]["answer"], "A student response")

        answer["answer"] = "Updated response"
        self.student.emit("submit_answer", answer, callback=True)
        with closing(sqlite3.connect(live_realtime.DB_PATH)) as conn:
            count = conn.execute(
                "SELECT COUNT(*) FROM responses WHERE session_id=? AND question_id=?",
                (self.session_id, "q_test"),
            ).fetchone()[0]
        self.assertEqual(count, 1)

        self.teacher.emit("teacher_lock_question", {
            "session_id": self.session_id,
            "question_id": "q_test",
        })
        with closing(sqlite3.connect(live_realtime.DB_PATH)) as conn:
            count = conn.execute(
                "SELECT COUNT(*) FROM responses WHERE session_id=? AND question_id=?",
                (self.session_id, "q_test"),
            ).fetchone()[0]
        self.assertEqual(count, 1)


class SourceScrapingTests(unittest.TestCase):
    def test_extracts_article_text_and_omits_navigation(self):
        response = Mock()
        response.text = """
            <html><head><title>Test article</title></head>
            <body><nav>Navigation text</nav><article><p>Article body text.</p></article></body></html>
        """

        with patch("agent.requests.get", return_value=response) as get:
            result = agent._fetch_link_text("https://news.example/article")

        self.assertEqual(result["title"], "Test article")
        self.assertEqual(result["text"], "Article body text.")
        self.assertNotIn("Navigation text", result["text"])
        get.assert_called_once()


if __name__ == "__main__":
    unittest.main()

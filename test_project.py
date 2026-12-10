# Vocabulary Quest - Offline unit tests
# Uses example responses and a temporary database, not a live API key.

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import database
import gemini_api


class ProjectTests(unittest.TestCase):
    """Test Python scoring, JSON processing and SQLite persistence."""

    def test_scoring(self):
        """Verify that only correct responses count toward the score."""
        questions = [{'correct_index': n} for n in [0, 1, 2, 3, 0]]
        self.assertEqual(gemini_api.calculate_score(questions, [0, 1, 0, 3, 1]), 3)
        self.assertEqual(gemini_api.calculate_score(questions, [0, 1, 2, 3, 0]), 5)
        self.assertEqual(gemini_api.calculate_score(questions, [1, 2, 3, 0, 1]), 0)
        with self.assertRaises(ValueError):
            gemini_api.calculate_score(questions, [0])

    def test_vocabulary(self):
        """Verify that ten complete, distinct words are accepted."""
        words = [{'word': str(n), 'pronunciation': str(n), 'translation': 'meaning',
                  'sentence': 'example', 'sentence_translation': 'English'} for n in range(10)]
        with patch('gemini_api.generate_json', return_value={'words': words}):
            self.assertEqual(gemini_api.generate_vocabulary('Spanish', 'Food'), words)
        with patch('gemini_api.generate_json', return_value={'words': words[:9]}):
            with self.assertRaises(ValueError):
                gemini_api.generate_vocabulary('Spanish', 'Food')

    def test_quiz(self):
        """Verify quiz question count, answer index and option validation."""
        questions = [{'question': f'Question {n}', 'options': ['A', 'B', 'C', 'D'],
                      'correct_index': n % 4} for n in range(5)]
        with patch('gemini_api.generate_json', return_value={'questions': questions}):
            self.assertEqual(gemini_api.generate_quiz('Spanish', []), questions)
        questions[0]['correct_index'] = 4
        with patch('gemini_api.generate_json', return_value={'questions': questions}):
            with self.assertRaises(ValueError):
                gemini_api.generate_quiz('Spanish', [])

    def test_database(self):
        """Verify that saved lessons and scores survive new connections."""
        with tempfile.TemporaryDirectory() as directory:
            with patch('database.DB_PATH', Path(directory) / 'test.db'):
                database.initialize_database()
                self.assertEqual(database.get_sessions(), [])
                words = [{'word': '你好', 'translation': 'Hello'}]
                session = database.save_session('Mandarin Chinese', 'Greetings', words)
                self.assertIsNone(database.get_sessions()[0]['score'])
                database.save_score(session, 4, 5)
                record = database.get_sessions()[0]
                self.assertEqual(record['vocabulary'], words)
                self.assertEqual(record['score'], 4)
                self.assertEqual(record['total'], 5)
                self.assertEqual(record['language'], 'Mandarin Chinese')


if __name__ == '__main__':
    unittest.main()

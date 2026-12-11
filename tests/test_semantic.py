"""Meaning match: the backup method, and the model code with a stand-in."""
import unittest

import numpy

import common  # noqa: F401  (sets the import path)
from ai_engine.semantic_matcher import BACKUP, MODEL, SemanticMatcher, chunks


class StandInModel:
    def encode(self, texts, normalize_embeddings=True):
        vectors = numpy.array([[t.count("python") + 0.01, t.count("paint") + 0.01]
                               for t in texts])
        return vectors / numpy.linalg.norm(vectors, axis=1, keepdims=True)


class SemanticTests(unittest.TestCase):
    JOB = "python developer building python web services"

    def check(self, matcher, method):
        good, used, passage = matcher.score(self.JOB, "I write python web services")
        bad = matcher.score(self.JOB, "I paint walls and paint doors")[0]
        self.assertEqual(used, method)
        self.assertTrue(0 <= bad < good <= 100)
        self.assertIn("python", passage)

    def test_backup_when_model_is_unavailable(self):
        self.check(SemanticMatcher(use_model=False), BACKUP)

    def test_model_path(self):
        matcher = SemanticMatcher()
        matcher._model = StandInModel()
        self.check(matcher, MODEL)

    def test_long_text_is_split(self):
        self.assertEqual(len(chunks("word " * 500)), 5)
        self.assertEqual(SemanticMatcher(use_model=False).score("the", "the")[0], 0.0)


if __name__ == "__main__":
    unittest.main()

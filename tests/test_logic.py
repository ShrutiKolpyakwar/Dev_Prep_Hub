import sys
import os

# 👉 VERY IMPORTANT: add project root (where logic.py lives) to sys.path
CURRENT_DIR = os.path.dirname(__file__)
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, ".."))
sys.path.append(PROJECT_ROOT)

import unittest
from logic import ProgressCalculator, ProblemRecommender


class TestLogic(unittest.TestCase):
    def setUp(self):
        self.submissions = [
            {"problem_id": 1, "status": "Accepted", "topic": "Array"},
            {"problem_id": 2, "status": "Wrong", "topic": "Array"},
            {"problem_id": 3, "status": "Accepted", "topic": "String"},
        ]
        self.problems = [
            {"id": 1, "topic": "Array", "difficulty": "Easy"},
            {"id": 2, "topic": "Array", "difficulty": "Medium"},
            {"id": 3, "topic": "String", "difficulty": "Easy"},
            {"id": 4, "topic": "Tree", "difficulty": "Easy"},
        ]

    def test_total_solved(self):
        pc = ProgressCalculator(self.submissions)
        self.assertEqual(pc.total_solved(), 2)

    def test_accuracy(self):
        pc = ProgressCalculator(self.submissions)
        self.assertEqual(pc.accuracy(), round(2 / 3 * 100, 2))

    def test_recommend(self):
        pr = ProblemRecommender(self.submissions, self.problems)
        recs = pr.recommend()
        # none of the recommended ids should be already solved (1 or 3)
        self.assertTrue(all(p["id"] not in (1, 3) for p in recs))


if __name__ == "__main__":
    unittest.main()

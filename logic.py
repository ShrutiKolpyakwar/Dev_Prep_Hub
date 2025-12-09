from collections import Counter


class ProgressCalculator:
    def __init__(self, submissions):
        """
        submissions: list of rows, each having:
        - status
        - topic
        - problem_id
        """
        self.submissions = submissions

    def total_solved(self):
        solved = [s for s in self.submissions if s["status"] == "Accepted"]
        solved_ids = {s["problem_id"] for s in solved}
        return len(solved_ids)

    def accuracy(self):
        total = len(self.submissions)
        if total == 0:
            return 0.0
        correct = sum(1 for s in self.submissions if s["status"] == "Accepted")
        return round((correct / total) * 100, 2)

    def topic_wise_stats(self):
        solved = [s for s in self.submissions if s["status"] == "Accepted"]
        topics = [s["topic"] for s in solved]
        return Counter(topics)


class ProblemRecommender:
    def __init__(self, submissions, all_problems):
        """
        submissions: list of submissions rows
        all_problems: list of problems rows
        """
        self.submissions = submissions
        self.all_problems = all_problems

    def _get_weak_topics(self):
        total_per_topic = Counter(s["topic"] for s in self.submissions)
        accepted_per_topic = Counter(
            s["topic"] for s in self.submissions if s["status"] == "Accepted"
        )

        weak_topics = []
        for topic, total in total_per_topic.items():
            correct = accepted_per_topic.get(topic, 0)
            if total > 0:
                acc = correct / total
                if acc < 0.6:
                    weak_topics.append(topic)
        return weak_topics

    def recommend(self, limit=5):
        solved_problem_ids = {
            s["problem_id"]
            for s in self.submissions
            if s["status"] == "Accepted"
        }

        weak_topics = self._get_weak_topics()
        candidates = []

        for p in self.all_problems:
            if p["id"] in solved_problem_ids:
                continue
            if weak_topics and p["topic"] not in weak_topics:
                continue
            candidates.append(p)

        difficulty_order = {"Easy": 1, "Medium": 2, "Hard": 3}
        candidates.sort(
            key=lambda p: (difficulty_order.get(p["difficulty"], 99), p["id"])
        )
        return candidates[:limit]


class MistakeAnalyzer:
    """
    Simple heuristic-based analyzer.
    Looks for common patterns in the submitted code.
    """

    def __init__(self, code, problem, status):
        self.code = code
        self.problem = problem
        self.status = status

    def analyze(self):
        mistakes = []

        # 1. Infinite loop suspicion: while True without break
        if "while True" in self.code and "break" not in self.code:
            mistakes.append(
                (
                    "Possible infinite loop",
                    "Found 'while True' without a 'break' statement.",
                )
            )

        # 2. Missing empty array check in Array problems
        if self.problem["topic"] == "Array":
            uses_len_nums = "len(nums" in self.code
            has_empty_guard = ("if not nums" in self.code) or (
                "len(nums)" in self.code and "== 0" in self.code
            )
            if uses_len_nums and not has_empty_guard:
                mistakes.append(
                    (
                        "Missing edge case for empty array",
                        "Code uses len(nums) but has no explicit check for an empty array. "
                        "Add a guard like 'if not nums:' before looping.",
                    )
                )

        # 3. Possible unnecessary extra array (space complexity)
        if (
            "len(" in self.code
            and (
                "[0] * len(" in self.code
                or "nums[:]" in self.code
                or ".copy()" in self.code
            )
        ):
            mistakes.append(
                (
                    "Possible extra array (higher space complexity)",
                    "Detected creation of an extra array that may not be needed. "
                    "This can increase space from O(1) to O(n).",
                )
            )

        return mistakes

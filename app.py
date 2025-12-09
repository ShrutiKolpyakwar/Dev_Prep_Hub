import io
import contextlib
from collections import Counter

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    g,
)

from db import (
    fetch_all_problems,
    fetch_problem,
    fetch_user_submissions,
    insert_submission,
    insert_mistakes,
    fetch_recent_mistakes,
    fetch_all_topics,
    fetch_user_by_username,
    fetch_user_by_id,
    create_user,
)

from logic import ProgressCalculator, ProblemRecommender, MistakeAnalyzer

app = Flask(__name__)
app.secret_key = "devprep-secret-key"  # demo secret, fine for project


# ----------------- Helpers ----------------- #

def get_current_user_id():
    return session.get("user_id")


@app.before_request
def load_logged_in_user():
    user_id = session.get("user_id")
    if user_id is None:
        g.user = None
    else:
        g.user = fetch_user_by_id(user_id)


@app.context_processor
def inject_user_and_header_stats():
    """Inject current_user and header stats into all templates (for navbar)."""
    if getattr(g, "user", None):
        subs = fetch_user_submissions(g.user["id"])
        pc = ProgressCalculator(subs)
        return {
            "current_user": g.user,
            "header_total_solved": pc.total_solved(),
            "header_accuracy": pc.accuracy(),
        }
    return {
        "current_user": None,
        "header_total_solved": 0,
        "header_accuracy": 0,
    }


# ----------------- Auth routes ----------------- #

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        user = fetch_user_by_username(username)

        # simple check: plain-text password (OK for demo project)
        if user and user["password"] == password:
            session.clear()
            session["user_id"] = user["id"]
            return redirect(url_for("dashboard"))

        # optional: auto-create user if not exists
        if not user:
            new_id = create_user(username, password)
            session.clear()
            session["user_id"] = new_id
            return redirect(url_for("dashboard"))

        error = "Invalid username or password."
        return render_template("login.html", error=error)

    # GET
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ----------------- Main pages ----------------- #

@app.route("/")
def dashboard():
    user_id = get_current_user_id()
    if not user_id:
        return redirect(url_for("login"))

    submissions = fetch_user_submissions(user_id)
    all_problems = fetch_all_problems()

    pc = ProgressCalculator(submissions)
    pr = ProblemRecommender(submissions, all_problems)

    recent_mistakes = fetch_recent_mistakes(user_id, days=7)
    mistake_counts = Counter(m["type"] for m in recent_mistakes)

    topics = fetch_all_topics()

    return render_template(
        "dashboard.html",
        total_solved=pc.total_solved(),
        accuracy=pc.accuracy(),
        topic_stats=pc.topic_wise_stats(),
        recommendations=pr.recommend(),
        mistake_counts=mistake_counts,
        topics=topics,
    )


@app.route("/problems")
def problems():
    topic = request.args.get("topic")
    difficulty = request.args.get("difficulty")
    problems = fetch_all_problems(topic, difficulty)
    topics = fetch_all_topics()
    return render_template(
        "problems.html",
        problems=problems,
        topics=topics,
        selected_topic=topic,
        selected_difficulty=difficulty,
    )


@app.route("/problems/<int:problem_id>")
def problem_detail(problem_id):
    problem = fetch_problem(problem_id)
    if not problem:
        return "Problem not found", 404

    return render_template(
        "problem_detail.html",
        problem=problem,
        status=None,
        result_output=None,
        expected_output=problem["example_output"] or "",
        error=None,
        code="",
        coach_messages=[],
        fix_suggestions=[],
    )


# ----------------- Submission + Judge + AI Coach ----------------- #

@app.route("/problems/<int:problem_id>/submit", methods=["POST"])
def submit(problem_id):
    user_id = get_current_user_id()
    if not user_id:
        return redirect(url_for("login"))

    problem = fetch_problem(problem_id)
    if not problem:
        return "Problem not found", 404

    code = request.form.get("code", "")
    language = request.form.get("language", "Python")

    status = "Wrong"
    result_output = ""
    expected_output = problem["example_output"] or ""
    error = None

    if language == "Python":
        local_env = {}
        try:
            # load user definitions
            exec(code, {}, local_env)

            if problem["title"] == "Two Sum":
                if "two_sum" not in local_env:
                    error = "Please define a function named two_sum(nums, target)"
                else:
                    nums = [2, 7, 11, 15]
                    target = 9
                    result = local_env["two_sum"](nums, target)
                    result_output = str(result)
                    if str(result) in ("[0, 1]", "(0, 1)", "0 1"):
                        status = "Accepted"
                    else:
                        status = "Wrong"
            else:
                # generic: run code and capture stdout
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    exec(code, {}, local_env)
                result_output = buf.getvalue() or "(no output)"
        except Exception as e:
            error = str(e)
            status = "Wrong"
    else:
        error = "Automatic judging is only implemented for Python right now."

    # store submission and get id
    submission_id = insert_submission(
        user_id, problem_id, code, language, status
    )

    # analyze cognitive mistakes & store them
    analyzer = MistakeAnalyzer(code, problem, status)
    mistakes = analyzer.analyze()
    insert_mistakes(user_id, submission_id, mistakes)

    # 👉 AI Code Coach: generate human-style feedback + auto-fix suggestions
    coach_messages = []
    fix_suggestions = []

    for m_type, details in mistakes:
        if m_type == "Possible infinite loop":
            coach_messages.append(
                "Your solution may work for some inputs, but you used 'while True' "
                "without a break. If no pair exists or input changes, this loop "
                "might never terminate. Consider using a 'for' loop or a 'while' "
                "loop with a clear condition like 'while i < len(nums)'."
            )

            fix_suggestions.append({
                "title": "Replace 'while True' with a bounded loop",
                "code": """def two_sum(nums, target):
    i = 0
    while i < len(nums):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                return [i, j]
        i += 1
    return [-1, -1]"""
            })

        elif m_type == "Missing edge case for empty array":
            coach_messages.append(
                "You use the array length but never check for an empty array. "
                "In real scenarios, nums could be []. Add a guard like "
                "'if not nums: return ...' to handle this edge case safely."
            )

            fix_suggestions.append({
                "title": "Add an empty-array guard before looping",
                "code": """def two_sum(nums, target):
    if not nums:
        return [-1, -1]

    seen = {}
    for i, num in enumerate(nums):
        diff = target - num
        if diff in seen:
            return [seen[diff], i]
        seen[num] = i
    return [-1, -1]"""
            })

        elif m_type == "Possible extra array (higher space complexity)":
            coach_messages.append(
                "You are creating an extra array (like 'nums[:]' or a copy). "
                "This increases space usage from O(1) to O(n). Try working "
                "directly on the original list unless a copy is truly needed."
            )

            fix_suggestions.append({
                "title": "Avoid unnecessary array copy",
                "code": """def two_sum(nums, target):
    # Work directly on nums instead of nums[:]
    seen = {}
    for i, num in enumerate(nums):
        diff = target - num
        if diff in seen:
            return [seen[diff], i]
        seen[num] = i
    return [-1, -1]"""
            })

    return render_template(
        "problem_detail.html",
        problem=problem,
        status=status,
        result_output=result_output,
        expected_output=expected_output,
        error=error,
        code=code,
        coach_messages=coach_messages,
        fix_suggestions=fix_suggestions,
    )


# ----------------- Run app ----------------- #

if __name__ == "__main__":
    app.run(debug=True)

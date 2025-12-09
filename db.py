import sqlite3

DB_NAME = "devprep.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # access columns by name
    return conn


def fetch_all_problems(topic=None, difficulty=None):
    conn = get_connection()
    cur = conn.cursor()
    query = "SELECT * FROM problems WHERE 1=1"
    params = []

    if topic:
        query += " AND topic = ?"
        params.append(topic)
    if difficulty:
        query += " AND difficulty = ?"
        params.append(difficulty)

    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()
    return rows


def fetch_problem(problem_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM problems WHERE id = ?", (problem_id,))
    row = cur.fetchone()
    conn.close()
    return row


def insert_submission(user_id, problem_id, code, language, status):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO submissions (user_id, problem_id, code, language, status)
        VALUES (?, ?, ?, ?, ?)
        """,
        (user_id, problem_id, code, language, status),
    )
    conn.commit()
    submission_id = cur.lastrowid
    conn.close()
    return submission_id


def fetch_user_submissions(user_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT s.*, p.topic
        FROM submissions s
        JOIN problems p ON s.problem_id = p.id
        WHERE s.user_id = ?
        ORDER BY s.created_at DESC
        """,
        (user_id,),
    )
    rows = cur.fetchall()
    conn.close()
    return rows


def insert_mistakes(user_id, submission_id, mistakes):
    """
    mistakes: list of (type, details) tuples
    """
    if not mistakes:
        return
    conn = get_connection()
    cur = conn.cursor()
    for m_type, details in mistakes:
        cur.execute(
            """
            INSERT INTO cognitive_mistakes (user_id, submission_id, type, details)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, submission_id, m_type, details),
        )
    conn.commit()
    conn.close()


def fetch_recent_mistakes(user_id, days=7):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT type, details, created_at
        FROM cognitive_mistakes
        WHERE user_id = ?
          AND created_at >= datetime('now', ?)
        ORDER BY created_at DESC
        """,
        (user_id, f"-{days} days"),
    )
    rows = cur.fetchall()
    conn.close()
    return rows

def fetch_all_topics():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT topic FROM problems ORDER BY topic")
    rows = cur.fetchall()
    conn.close()
    # rows are sqlite3.Row, convert to plain list
    return [r["topic"] for r in rows]

def fetch_user_by_username(username):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    row = cur.fetchone()
    conn.close()
    return row


def fetch_user_by_id(user_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    return row


def create_user(username: str, password: str) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (username, password) VALUES (?, ?)",
        (username, password),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id

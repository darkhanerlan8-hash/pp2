"""PostgreSQL leaderboard via psycopg2.

If the database is not reachable, the game still runs: results are just not saved,
and the menu shows a warning.
"""
import psycopg2

from config import DB_CONFIG

SCHEMA = """
CREATE TABLE IF NOT EXISTS players (
    id       SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL
);
CREATE TABLE IF NOT EXISTS game_sessions (
    id            SERIAL PRIMARY KEY,
    player_id     INTEGER REFERENCES players(id),
    score         INTEGER   NOT NULL,
    level_reached INTEGER   NOT NULL,
    played_at     TIMESTAMP DEFAULT NOW()
);
"""

available = False
error_message = ""


def connect():
    return psycopg2.connect(**DB_CONFIG, connect_timeout=3)


def init_db():
    """Create the tables if they do not exist. Returns True if the DB works."""
    global available, error_message
    try:
        with connect() as conn, conn.cursor() as cur:
            cur.execute(SCHEMA)
        available = True
        error_message = ""
    except UnicodeDecodeError:
        # On Russian/Kazakh Windows the server's error text is not UTF-8;
        # this almost always means a wrong password in config.py.
        available = False
        error_message = "Cannot connect: check the password in config.py"
    except Exception as e:  # psycopg2.Error, wrong settings, server off
        available = False
        text = str(e).strip()
        error_message = text.splitlines()[0] if text else "database error"
    return available


def get_or_create_player(cur, username):
    cur.execute(
        "INSERT INTO players (username) VALUES (%s) ON CONFLICT (username) DO NOTHING",
        (username,),
    )
    cur.execute("SELECT id FROM players WHERE username = %s", (username,))
    return cur.fetchone()[0]


def save_result(username, score, level):
    if not available:
        return False
    try:
        with connect() as conn, conn.cursor() as cur:
            pid = get_or_create_player(cur, username)
            cur.execute(
                "INSERT INTO game_sessions (player_id, score, level_reached) VALUES (%s, %s, %s)",
                (pid, score, level),
            )
        return True
    except Exception:
        return False


def personal_best(username):
    if not available:
        return 0
    try:
        with connect() as conn, conn.cursor() as cur:
            cur.execute(
                """SELECT COALESCE(MAX(s.score), 0)
                   FROM game_sessions s JOIN players p ON p.id = s.player_id
                   WHERE p.username = %s""",
                (username,),
            )
            return cur.fetchone()[0]
    except Exception:
        return 0


def top10():
    """List of (username, score, level, played_at) - all-time top 10."""
    if not available:
        return []
    try:
        with connect() as conn, conn.cursor() as cur:
            cur.execute(
                """SELECT p.username, s.score, s.level_reached, s.played_at
                   FROM game_sessions s JOIN players p ON p.id = s.player_id
                   ORDER BY s.score DESC, s.played_at ASC
                   LIMIT 10"""
            )
            return cur.fetchall()
    except Exception:
        return []

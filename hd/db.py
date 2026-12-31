"""SQLite storage. Every value goes in through ? placeholders. No raw text is stored."""
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

from hd import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS requests(
  id INTEGER PRIMARY KEY, created_at TEXT NOT NULL,
  source_chars INTEGER NOT NULL, answer_chars INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS verdicts(
  id INTEGER PRIMARY KEY, request_id INTEGER NOT NULL REFERENCES requests(id),
  verdict TEXT NOT NULL, support_score REAL NOT NULL, confidence REAL NOT NULL,
  model_version TEXT NOT NULL, response_ms REAL NOT NULL, cut_off INTEGER NOT NULL,
  created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS eval_runs(
  id INTEGER PRIMARY KEY, created_at TEXT NOT NULL, model_version TEXT NOT NULL,
  split TEXT NOT NULL, n INTEGER NOT NULL, quick INTEGER NOT NULL, cut_off INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS eval_results(
  run_id INTEGER NOT NULL REFERENCES eval_runs(id), metric TEXT NOT NULL, value REAL NOT NULL);
"""

QUERIES = {
    # GROUP BY
    "by_model": """
        SELECT model_version, verdict, COUNT(*) AS n, AVG(response_ms) AS avg_ms
        FROM verdicts GROUP BY model_version, verdict ORDER BY n DESC""",
    # JOIN + window function: rolling latency over the last 10 checks per model
    "recent": """
        SELECT r.id, r.created_at, r.answer_chars, v.verdict, v.confidence, v.response_ms,
               AVG(v.response_ms) OVER (PARTITION BY v.model_version ORDER BY v.id
                   ROWS BETWEEN 9 PRECEDING AND CURRENT ROW) AS rolling_ms
        FROM requests r JOIN verdicts v ON v.request_id = r.id
        ORDER BY r.id DESC LIMIT ?""",
    # JOIN + window function: rank full evaluation runs by F1
    "leaderboard": """
        SELECT e.model_version, e.n, m.value AS f1, e.created_at,
               RANK() OVER (ORDER BY m.value DESC) AS position
        FROM eval_runs e JOIN eval_results m ON m.run_id = e.id
        WHERE m.metric = ? AND e.quick = ?""",
}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@contextmanager
def connect():
    path = config.db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        with conn:  # commit, or roll back on error
            yield conn
    finally:
        conn.close()


def init() -> None:
    with connect() as c:
        c.executescript(SCHEMA)


def save_check(source_chars, answer_chars, verdict, support, confidence, version, ms, cut) -> int:
    with connect() as c:
        rid = c.execute("INSERT INTO requests(created_at, source_chars, answer_chars) "
                        "VALUES (?, ?, ?)", (_now(), source_chars, answer_chars)).lastrowid
        c.execute("INSERT INTO verdicts(request_id, verdict, support_score, confidence, "
                  "model_version, response_ms, cut_off, created_at) VALUES (?,?,?,?,?,?,?,?)",
                  (rid, verdict, support, confidence, version, ms, int(cut), _now()))
    return rid


def save_eval(version, split, n, quick, cut_off, metrics: dict) -> None:
    with connect() as c:
        run_id = c.execute("INSERT INTO eval_runs(created_at, model_version, split, n, quick, "
                           "cut_off) VALUES (?,?,?,?,?,?)",
                           (_now(), version, split, n, int(quick), cut_off)).lastrowid
        c.executemany("INSERT INTO eval_results(run_id, metric, value) VALUES (?,?,?)",
                      [(run_id, k, v) for k, v in metrics.items()])


def query(name: str, params: tuple = ()) -> list[dict]:
    with connect() as c:
        return [dict(row) for row in c.execute(QUERIES[name], params)]

from app.db.connection import get_connection


class ChatLogRepository:
    def __init__(self, db_path: str):
        self.db_path = db_path

    def save(self, *, session_id: str, user_message: str, assistant_message: str, intent: str):
        conn = get_connection(self.db_path)
        try:
            conn.execute(
                """
                INSERT INTO chat_logs (session_id, user_message, assistant_message, intent)
                VALUES (?, ?, ?, ?)
                """,
                (session_id, user_message, assistant_message, intent),
            )
            conn.commit()
        finally:
            conn.close()

    def list_sessions(self, limit: int = 20) -> list[dict]:
        conn = get_connection(self.db_path)
        try:
            rows = conn.execute(
                """
                SELECT session_id,
                       MIN(created_at) AS started_at,
                       COUNT(*) AS turn_count,
                       MIN(user_message) AS first_message
                FROM chat_logs
                GROUP BY session_id
                ORDER BY started_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

    def get_session(self, session_id: str) -> list[dict]:
        conn = get_connection(self.db_path)
        try:
            rows = conn.execute(
                """
                SELECT user_message, assistant_message, intent, created_at
                FROM chat_logs
                WHERE session_id = ?
                ORDER BY created_at ASC
                """,
                (session_id,),
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

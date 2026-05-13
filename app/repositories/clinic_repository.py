from app.db.connection import get_connection


class ClinicRepository:
    def __init__(self, db_path: str):
        self.db_path = db_path

    def list_by_category(self, category: str) -> list[dict]:
        conn = get_connection(self.db_path)
        try:
            rows = conn.execute(
                "SELECT title, content FROM clinic_info WHERE category = ? ORDER BY id ASC",
                (category,),
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

    def list_all(self) -> list[dict]:
        conn = get_connection(self.db_path)
        try:
            rows = conn.execute(
                "SELECT category, title, content FROM clinic_info ORDER BY id ASC"
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

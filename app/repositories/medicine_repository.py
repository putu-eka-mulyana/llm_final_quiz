from app.db.connection import get_connection


class MedicineRepository:
    def __init__(self, db_path: str):
        self.db_path = db_path

    def search_by_name(self, term: str) -> list[dict]:
        conn = get_connection(self.db_path)
        try:
            rows = conn.execute(
                """
                SELECT *
                FROM medicines
                WHERE is_active = 1 AND LOWER(name) LIKE ?
                ORDER BY name ASC
                """,
                (f"%{term.lower()}%",),
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

    def list_faqs(self, medicine_id: int) -> list[dict]:
        conn = get_connection(self.db_path)
        try:
            rows = conn.execute(
                "SELECT question, answer FROM medicine_faqs WHERE medicine_id = ? ORDER BY id ASC",
                (medicine_id,),
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

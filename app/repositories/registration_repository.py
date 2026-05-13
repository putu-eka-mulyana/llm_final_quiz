from app.db.connection import get_connection


class RegistrationRepository:
    def __init__(self, db_path: str):
        self.db_path = db_path

    def create(self, phone_number: str, complaint: str) -> dict:
        conn = get_connection(self.db_path)
        try:
            cursor = conn.execute(
                """
                INSERT INTO patient_registrations (phone_number, complaint, status)
                VALUES (?, ?, 'new')
                """,
                (phone_number, complaint),
            )
            conn.commit()
            row = conn.execute(
                "SELECT id, phone_number, complaint, status FROM patient_registrations WHERE id = ?",
                (cursor.lastrowid,),
            ).fetchone()
            return dict(row)
        except Exception:
            try:
                conn.rollback()
            except Exception:
                pass
            raise
        finally:
            conn.close()

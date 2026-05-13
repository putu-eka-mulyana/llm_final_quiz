from app.db.connection import get_connection


class DoctorRepository:
    def __init__(self, db_path: str):
        self.db_path = db_path

    def list_schedules(self, search_term: str = "") -> list[dict]:
        conn = get_connection(self.db_path)
        try:
            rows = conn.execute(
                """
                SELECT
                    doctors.name AS doctor_name,
                    doctors.specialty,
                    doctor_schedules.day_of_week,
                    doctor_schedules.start_time,
                    doctor_schedules.end_time,
                    doctor_schedules.room,
                    doctor_schedules.notes
                FROM doctor_schedules
                JOIN doctors ON doctors.id = doctor_schedules.doctor_id
                WHERE doctors.is_active = 1
                  AND doctor_schedules.is_active = 1
                  AND (LOWER(doctors.name) LIKE ? OR LOWER(doctors.specialty) LIKE ?)
                ORDER BY
                    doctors.name ASC,
                    CASE doctor_schedules.day_of_week
                        WHEN 'Senin' THEN 1
                        WHEN 'Selasa' THEN 2
                        WHEN 'Rabu' THEN 3
                        WHEN 'Kamis' THEN 4
                        WHEN 'Jumat' THEN 5
                        WHEN 'Sabtu' THEN 6
                        WHEN 'Minggu' THEN 7
                        ELSE 8
                    END ASC,
                    doctor_schedules.start_time ASC
                """,
                (f"%{search_term.lower()}%", f"%{search_term.lower()}%"),
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

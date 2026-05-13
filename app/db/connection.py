from pathlib import Path
import sqlite3


BASE_DIR = Path(__file__).resolve().parents[2]
SCHEMA_PATH = BASE_DIR / "app" / "db" / "schema.sql"
SEED_PATH = BASE_DIR / "app" / "db" / "seed.sql"



def get_connection(db_path: str) -> sqlite3.Connection:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn



def init_db(db_path: str, with_seed: bool = True) -> None:
    conn = get_connection(db_path)
    try:
        script_parts = ["BEGIN;", SCHEMA_PATH.read_text()]
        if with_seed:
            script_parts.append(SEED_PATH.read_text())
        script_parts.append("COMMIT;")
        conn.executescript("\n".join(script_parts))
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

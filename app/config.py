from dataclasses import dataclass
import os

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    google_api_key: str
    google_model_name: str
    sqlite_db_path: str



def load_settings() -> Settings:
    return Settings(
        google_api_key=os.getenv("GOOGLE_API_KEY", ""),
        google_model_name=os.getenv("GOOGLE_MODEL_NAME", "gemini-2.5-flash"),
        sqlite_db_path=os.getenv("SQLITE_DB_PATH", "data/clinic.db"),
    )

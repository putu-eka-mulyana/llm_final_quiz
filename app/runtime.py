from app.config import load_settings
from app.db.connection import init_db
from app.graph.workflow import build_workflow
from app.repositories.clinic_repository import ClinicRepository
from app.repositories.doctor_repository import DoctorRepository
from app.repositories.medicine_repository import MedicineRepository
from app.repositories.registration_repository import RegistrationRepository
from app.services.intent_classifier import IntentClassifier
from app.services.registration_service import RegistrationService
from app.services.response_generator import ResponseGenerator
from app.services.safety_guard import SafetyGuard



def build_runtime():
    from langchain_google_genai import ChatGoogleGenerativeAI

    settings = load_settings()
    init_db(settings.sqlite_db_path)

    model_kwargs = {"model": settings.google_model_name}
    if settings.google_api_key:
        model_kwargs["google_api_key"] = settings.google_api_key
    model = ChatGoogleGenerativeAI(**model_kwargs)

    return build_workflow(
        classifier=IntentClassifier(model),
        medicine_repository=MedicineRepository(settings.sqlite_db_path),
        doctor_repository=DoctorRepository(settings.sqlite_db_path),
        clinic_repository=ClinicRepository(settings.sqlite_db_path),
        registration_service=RegistrationService(
            RegistrationRepository(settings.sqlite_db_path)
        ),
        response_generator=ResponseGenerator(model),
        safety_guard=SafetyGuard(),
    )

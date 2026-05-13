REGISTRATION_CONFIRMATION = (
    "Petugas sedang mengecek data Anda dan nanti petugas akan segera menelepon dan mengonfirmasi kepada Anda."
)

FALLBACK_RESPONSE = (
    "Maaf, saya belum yakin dengan pertanyaan Anda. Silakan perjelas atau hubungi petugas klinik."
)
ERROR_RESPONSE = (
    "Maaf, data sedang tidak dapat diakses. Silakan coba beberapa saat lagi atau hubungi petugas klinik."
)
MISSING_PHONE_RESPONSE = (
    "Mohon kirim nomor telepon Anda agar petugas dapat menghubungi Anda."
)
MISSING_COMPLAINT_RESPONSE = (
    "Mohon jelaskan keluhan Anda agar petugas dapat menindaklanjuti."
)
MISSING_PHONE_AND_COMPLAINT_RESPONSE = (
    "Mohon kirim nomor telepon dan keluhan Anda agar petugas dapat menindaklanjuti."
)


def build_nodes(
    *,
    classifier,
    medicine_repository,
    doctor_repository,
    clinic_repository,
    registration_service,
    response_generator,
    safety_guard,
):
    def run_safely(callback):
        try:
            return callback()
        except Exception as exc:
            return {"error": str(exc)}

    def classify_intent(state):
        def classify():
            result = classifier.classify(
                state["user_message"],
                state.get("chat_history", []),
            )
            return {
                "intent": result["intent"],
                "entities": result["entities"],
            }

        return run_safely(classify)

    def load_medicine_data(state):
        return run_safely(
            lambda: {
                "retrieved_data": medicine_repository.search_by_name(
                    state.get("entities", {}).get("search_term", "")
                )
            }
        )

    def load_schedule_data(state):
        return run_safely(
            lambda: {
                "retrieved_data": doctor_repository.list_schedules(
                    state.get("entities", {}).get("search_term", "")
                )
            }
        )

    def load_clinic_data(state):
        def load_items():
            search_term = state.get("entities", {}).get("search_term", "")
            if search_term:
                return clinic_repository.list_by_category(search_term)
            return clinic_repository.list_all()

        return run_safely(lambda: {"retrieved_data": load_items()})

    def prepare_registration(state):
        def prepare():
            entities = state.get("entities", {})
            prepared = registration_service.prepare(
                phone_number=entities.get(
                    "phone_number",
                    state.get("registration_phone_number", ""),
                ),
                complaint=entities.get(
                    "complaint",
                    state.get("registration_complaint", ""),
                ),
            )
            response = ""
            if prepared["missing_fields"] == ["phone_number"]:
                response = MISSING_PHONE_RESPONSE
            elif prepared["missing_fields"] == ["complaint"]:
                response = MISSING_COMPLAINT_RESPONSE
            elif prepared["missing_fields"]:
                response = MISSING_PHONE_AND_COMPLAINT_RESPONSE
            return {
                "registration_phone_number": prepared["phone_number"],
                "registration_complaint": prepared["complaint"],
                "missing_fields": prepared["missing_fields"],
                "final_response": response,
            }

        return run_safely(prepare)

    def save_registration(state):
        return run_safely(
            lambda: {
                "retrieved_data": registration_service.save(
                    phone_number=state["registration_phone_number"],
                    complaint=state["registration_complaint"],
                ),
                "final_response": REGISTRATION_CONFIRMATION,
            }
        )

    def generate_response(state):
        def generate():
            draft = response_generator.generate(
                user_message=state["user_message"],
                intent=state["intent"],
                retrieved_data=state.get("retrieved_data", []),
            )
            return {"final_response": safety_guard.apply(state["user_message"], draft)}

        return run_safely(generate)

    def fallback_response(state):
        def generate():
            draft = response_generator.generate(
                user_message=state["user_message"],
                intent=state.get("intent", "fallback"),
                retrieved_data=[],
            )
            return {"final_response": safety_guard.apply(state["user_message"], draft)}

        return run_safely(generate)

    def error_response(state):
        return {"final_response": ERROR_RESPONSE}

    return {
        "classify_intent": classify_intent,
        "load_medicine_data": load_medicine_data,
        "load_schedule_data": load_schedule_data,
        "load_clinic_data": load_clinic_data,
        "prepare_registration": prepare_registration,
        "save_registration": save_registration,
        "generate_response": generate_response,
        "fallback_response": fallback_response,
        "error_response": error_response,
    }

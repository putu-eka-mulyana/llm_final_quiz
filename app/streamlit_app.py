import uuid

from app.runtime import build_runtime
from app.repositories.chat_log_repository import ChatLogRepository
from app.config import load_settings


def run_turn(*, workflow, session_id: str, user_message: str, chat_history: list[dict]):
    result = workflow.invoke(
        {
            "session_id": session_id,
            "user_message": user_message,
            "chat_history": chat_history,
        }
    )
    return result["final_response"], result.get("intent", "fallback")


def main():
    import streamlit as st

    st.set_page_config(page_title="Clinic CS Agent", page_icon="💬", layout="wide")

    settings = load_settings()
    chat_log_repo = ChatLogRepository(settings.sqlite_db_path)

    if "workflow" not in st.session_state:
        st.session_state.workflow = build_runtime()
    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "viewing_history" not in st.session_state:
        st.session_state.viewing_history = False

    
    with st.sidebar:
        st.header("Riwayat Percakapan")

        if st.button("+ Percakapan Baru", use_container_width=True):
            st.session_state.session_id = str(uuid.uuid4())
            st.session_state.messages = []
            st.session_state.viewing_history = False
            st.rerun()

        st.divider()

        sessions = chat_log_repo.list_sessions(limit=20)
        if not sessions:
            st.caption("Belum ada riwayat percakapan.")
        for s in sessions:
            label = f"{s['started_at'][:16]}\n_{s['first_message'][:40]}..._" if len(s['first_message']) > 40 else f"{s['started_at'][:16]}\n_{s['first_message']}_"
            if st.button(label, key=s["session_id"], use_container_width=True):
                logs = chat_log_repo.get_session(s["session_id"])
                history_messages = []
                for log in logs:
                    history_messages.append({"role": "user", "content": log["user_message"]})
                    history_messages.append({"role": "assistant", "content": log["assistant_message"]})
                st.session_state.messages = history_messages
                st.session_state.session_id = s["session_id"]
                st.session_state.viewing_history = True
                st.rerun()

    
    st.title("AI Customer Service Klinik/Apotek")

    if st.session_state.viewing_history:
        st.info("Melihat riwayat percakapan. Ketik pesan untuk melanjutkan percakapan ini.")

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_message = st.chat_input("Tanyakan obat, jadwal dokter, atau info klinik")
    if not user_message:
        return

    st.session_state.viewing_history = False
    chat_history = list(st.session_state.messages)
    st.session_state.messages.append({"role": "user", "content": user_message})
    with st.chat_message("user"):
        st.markdown(user_message)

    reply, intent = run_turn(
        workflow=st.session_state.workflow,
        session_id=st.session_state.session_id,
        user_message=user_message,
        chat_history=chat_history,
    )

    chat_log_repo.save(
        session_id=st.session_state.session_id,
        user_message=user_message,
        assistant_message=reply,
        intent=intent,
    )

    st.session_state.messages.append({"role": "assistant", "content": reply})
    with st.chat_message("assistant"):
        st.markdown(reply)


if __name__ == "__main__":
    main()

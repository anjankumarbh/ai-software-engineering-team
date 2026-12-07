import json
import uuid

from datetime import datetime, timezone
from pathlib import Path


SESSIONS_FILE = Path("workflow_sessions.json")


def load_sessions():

    if not SESSIONS_FILE.exists():
        return []

    try:
        sessions = json.loads(
            SESSIONS_FILE.read_text()
        )

        if isinstance(sessions, list):
            return sessions

        return []

    except (json.JSONDecodeError, OSError):
        return []


def save_sessions(sessions: list[dict]):

    SESSIONS_FILE.write_text(
        json.dumps(
            sessions,
            indent=2
        )
    )


def create_session(
    user_request: str,
    execution_mode: str = "CLI"
):

    thread_id = (
        f"software-team-{uuid.uuid4().hex[:8]}"
    )

    session = {
        "thread_id": thread_id,
        "user_request": user_request,
        "session_status": "ACTIVE",
        "execution_mode": execution_mode,
        "created_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    sessions = load_sessions()

    sessions.append(
        session
    )

    save_sessions(
        sessions
    )

    return session


def cancel_session(thread_id: str):

    sessions = load_sessions()

    for session in sessions:

        if session["thread_id"] == thread_id:

            session["session_status"] = "CANCELLED"

            session["cancelled_at"] = datetime.now(
                timezone.utc
            ).isoformat()

            save_sessions(sessions)

            return session

    return None
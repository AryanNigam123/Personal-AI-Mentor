import json
from datetime import datetime

FILE_PATH = "sessions.json"


def load_sessions():
    """Load all saved sessions from sessions.json."""
    try:
        with open(FILE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def save_session(data: dict):
    """Append a new roadmap session to sessions.json with timestamp."""
    sessions = load_sessions()
    data["timestamp"] = datetime.now().strftime("%d-%m-%Y %H:%M")
    sessions.append(data)

    with open(FILE_PATH, "w", encoding="utf-8") as f:
        json.dump(sessions, f, indent=2, ensure_ascii=False)


def attach_progress_to_last_session(completed_tasks, all_tasks):
    """
    Attach progress info to the most recent session instead of creating a new one.
    This avoids breaking 'Recent Plans' sidebar.
    """
    sessions = load_sessions()
    if not sessions:
        return

    sessions[-1]["completed_tasks"] = completed_tasks
    sessions[-1]["all_tasks"] = all_tasks

    with open(FILE_PATH, "w", encoding="utf-8") as f:
        json.dump(sessions, f, indent=2, ensure_ascii=False)


def get_last_session():
    """Return the most recent session, or None if none exist."""
    sessions = load_sessions()
    if not sessions:
        return None
    return sessions[-1]

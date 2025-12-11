# storage.py
import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional

SESSIONS_FILE = "sessions.json"


def _read_sessions() -> List[Dict[str, Any]]:
    if not os.path.exists(SESSIONS_FILE):
        return []
    try:
        with open(SESSIONS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def _write_sessions(sessions: List[Dict[str, Any]]) -> None:
    # atomic-ish write
    tmp = SESSIONS_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(sessions, f, indent=2, ensure_ascii=False)
    os.replace(tmp, SESSIONS_FILE)


def save_session(session: Dict[str, Any]) -> None:
    """
    Append a new session. Session should include:
      - profile, goal, daily_time, roadmap
      - optionally: all_tasks (list), completed_tasks (list)
    This function adds timestamp if missing.
    """
    sessions = _read_sessions()
    if "timestamp" not in session:
        session["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    sessions.append(session)
    _write_sessions(sessions)


def load_sessions() -> List[Dict[str, Any]]:
    return _read_sessions()


def get_last_session() -> Optional[Dict[str, Any]]:
    s = _read_sessions()
    if not s:
        return None
    return s[-1]


def attach_progress_to_last_session(completed_tasks: List[str], all_tasks: List[str]) -> None:
    """
    Attach or update progress fields on the last saved session.
    If there is no session yet, create a new one with only progress (rare).
    """
    sessions = _read_sessions()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if not sessions:
        sessions = [{
            "profile": "",
            "goal": "",
            "daily_time": "",
            "roadmap": "",
            "timestamp": timestamp,
            "all_tasks": all_tasks,
            "completed_tasks": completed_tasks
        }]
    else:
        last = sessions[-1]
        last["all_tasks"] = all_tasks
        last["completed_tasks"] = completed_tasks
        last["progress_updated_at"] = timestamp
    _write_sessions(sessions)

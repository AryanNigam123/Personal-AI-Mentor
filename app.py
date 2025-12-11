import streamlit as st
from mentor_core import generate_roadmap
from storage import (
    save_session,
    load_sessions,
    attach_progress_to_last_session,
    get_last_session,
)

# -------- helper: extract today's tasks from markdown --------
def extract_today_tasks(markdown_text: str):
    """
    Parse the roadmap markdown and extract the bullet points
    under '## 📌 Today’s Tasks'.
    Returns a list of task strings.
    """
    lines = markdown_text.splitlines()
    tasks = []
    in_today_section = False

    for line in lines:
        stripped = line.strip()

        # Detect start of Today section
        if stripped.startswith("##") and "Today" in stripped:
            in_today_section = True
            continue

        # If we were in Today section and a new '##' appears → stop
        if in_today_section and stripped.startswith("## "):
            break

        # Collect bullet points while in Today section
        if in_today_section and (stripped.startswith("- ") or stripped.startswith("* ")):
            task = stripped[2:].strip()
            if task:
                tasks.append(task)

    return tasks

# -------- helper: recent_sessions_summary --------
def recent_sessions_summary(n=5):
    """
    Return a list of short summary strings for the last n sessions.
    Format: "TIMESTAMP — Goal (completed X/Y)" or just "TIMESTAMP — Goal".
    """
    sessions = load_sessions()
    if not sessions:
        return []
    last = sessions[-n:]
    out = []
    for s in reversed(last):
        ts = s.get("timestamp", "unknown time")
        goal = s.get("goal", "No goal")
        all_tasks = s.get("all_tasks") or []
        completed = s.get("completed_tasks") or []
        if all_tasks:
            out.append(f"{ts} — {goal} (Completed {len(completed)}/{len(all_tasks)})")
        else:
            out.append(f"{ts} — {goal}")
    return out

# ---------------- Page config ----------------
st.set_page_config(
    page_title="Personal AI Mentor",
    page_icon="🧠",
    layout="wide",
)

# ---------------- Global CSS (ChatGPT-like) ----------------
st.markdown(
    """
    <style>
        html, body, [class*="stApp"] {
            background-color: #050816;
            color: #e5e7eb;
            font-family: system-ui, -apple-system, BlinkMacSystemFont, "SF Pro Text",
                         "Segoe UI", sans-serif;
        }

        .block-container {
            padding-top: 2.5rem;
            padding-bottom: 2rem;
            max-width: 1200px;
        }

        .header-title {
            font-size: 2.4rem;
            font-weight: 700;
            letter-spacing: 0.03em;
        }

        .header-subtitle {
            font-size: 0.98rem;
            color: #9ca3af;
            margin-top: 0.35rem;
        }

        /* Sidebar */
        section[data-testid="stSidebar"] {
            background-color: #0b1120;
            border-right: 1px solid #111827;
        }

        /* Inputs */
        .stTextInput>div>div>input,
        .stTextArea>div>textarea {
            background-color: #020617;
            border-radius: 0.7rem;
            border: 1px solid #1f2937;
            color: #e5e7eb;
            font-size: 0.92rem;
        }

        .stTextInput>div>div>input:focus,
        .stTextArea>div>textarea:focus {
            border-color: #6366f1;
            box-shadow: 0 0 0 1px #6366f1;
        }

        /* Sidebar button */
        .stSidebar .stButton>button {
            width: 100%;
            background: linear-gradient(90deg, #4f46e5, #22c55e);
            color: white;
            border-radius: 999px;
            border: none;
            padding: 0.55rem 1.2rem;
            font-weight: 600;
            font-size: 0.9rem;
        }

        .stSidebar .stButton>button:hover {
            filter: brightness(1.06);
        }

        /* Chat column */
        .chat-wrapper {
            max-width: 780px;
            margin: 0 auto;
        }

        /* Card showing roadmap */
        .context-card {
            background-color: #020617;
            border-radius: 1rem;
            padding: 1rem 1.2rem;
            border: 1px solid #111827;
            box-shadow: 0 18px 45px rgba(0,0,0,0.45);
            font-size: 0.95rem;
        }

        /* Roadmap text styling */
        .chat-wrapper h2 {
            font-size: 1.45rem;
            margin-top: 1.6rem;
            margin-bottom: 0.5rem;
        }

        .chat-wrapper h3 {
            font-size: 1.1rem;
            margin-top: 1.2rem;
            margin-bottom: 0.35rem;
        }

        .chat-wrapper p, .chat-wrapper li {
            font-size: 0.98rem;
            line-height: 1.6;
        }

        .chat-wrapper ul, .chat-wrapper ol {
            padding-left: 1.2rem;
        }

        /* Chat input bar */
        div[data-testid="stChatInput"] > div > div {
            background-color: #020617;
            border-radius: 999px;
            border: 1px solid #1f2937;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------- Init session state ----------------
if "messages" not in st.session_state:
    st.session_state.messages = []  # each: {"role": "user"/"assistant", "content": str}

# ---------------- Sidebar: profile + history ----------------
st.sidebar.title("⚙️ Mentor Settings")

profile = st.sidebar.text_area(
    "Your background",
    "3rd year CSE student, know ML/DL, some DSA, starting GenAI seriously.",
    height=100,
)

goal = st.sidebar.text_input(
    "Your goal",
    "Become a GenAI engineer in 8–10 months and crack a good intern/full-time role.",
)

daily_time = st.sidebar.text_input(
    "Daily available time",
    "2 hours on weekdays, 4 hours on weekends.",
)

st.sidebar.markdown("### ⏱️ Recent Activity")
for line in recent_sessions_summary():
    st.sidebar.write(line)

# Show recent saved plans
st.sidebar.markdown("### 📚 Recent Plans")
sessions = load_sessions()
if not sessions:
    st.sidebar.write("No previous plans yet.")
else:
    # Show last 3 sessions (most recent first)
    for s in sessions[-3:][::-1]:
        st.sidebar.write(f"🕒 {s['timestamp']}")
        st.sidebar.write(f"**Goal:** {s['goal']}")
        st.sidebar.write(f"Time: {s['daily_time']}")
        st.sidebar.write("---")

# -------- Generate / refresh roadmap button --------
if st.sidebar.button("🚀 Generate / Refresh Roadmap"):
    if not profile or not goal or not daily_time:
        st.sidebar.warning("Please fill all the fields first.")
    else:
        # 1) Add to chat history (user message)
        user_summary = (
            f"**Profile:** {profile}\n\n"
            f"**Goal:** {goal}\n\n"
            f"**Time:** {daily_time}"
        )
        st.session_state.messages.append(
            {"role": "user", "content": user_summary}
        )

        # 2) Prepare progress context (if any previous session has progress)
        progress_text = None
        last_session = get_last_session()
        if last_session and "completed_tasks" in last_session:
            completed = last_session.get("completed_tasks", [])
            all_tasks = last_session.get("all_tasks", [])
            progress_text = (
                "Here is the user's previous daily progress:\n"
                f"- Tasks assigned earlier: {all_tasks}\n"
                f"- Tasks completed: {completed}\n\n"
                "Please adapt the new 8-week roadmap, this week's plan, "
                "and today's tasks to reflect this progress. "
                "Carry over unfinished items where appropriate and adjust difficulty."
            )

        # 3) Call the AI mentor (with optional progress)
        with st.spinner("Designing your personalized roadmap..."):
            # mentor_core.generate_roadmap should accept progress=None
            roadmap = generate_roadmap(
                profile,
                goal,
                daily_time,
                progress=progress_text,
            )

        # 4) Extract today's tasks and store them in session_state
        today_tasks = extract_today_tasks(roadmap)
        if today_tasks:
            st.session_state["today_tasks"] = today_tasks

        # 5) SAVE the session to disk (roadmap + core info + today's tasks)
        save_session({
            "profile": profile,
            "goal": goal,
            "daily_time": daily_time,
            "roadmap": roadmap,
            "all_tasks": today_tasks or [],
        })

        # 6) Add AI reply to chat history
        st.session_state.messages.append(
            {"role": "assistant", "content": roadmap}
        )

# -----------------------------------
# Day 7: Progress Update UI
# -----------------------------------
if "today_tasks" in st.session_state:
    st.markdown("### ✅ Update Today’s Progress")

    completed = []
    for i, task in enumerate(st.session_state["today_tasks"]):
        checkbox = st.checkbox(task, key=f"task_{i}")
        if checkbox:
            completed.append(task)

    if st.button("Save Progress"):
        # attach the progress to the last full session
        attach_progress_to_last_session(
            completed_tasks=completed,
            all_tasks=st.session_state["today_tasks"],
        )
        st.success("Progress saved!")
# -----------------------------------

# ---------------- Main header ----------------
st.markdown(
    """
    <div class="chat-wrapper">
        <div class="header-title">🧠 Personal AI Mentor</div>
        <div class="header-subtitle">
            Chat with a mentor that turns your background, goals, and time into a structured learning roadmap.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.write("")

# ---------------- Chat history (centered like ChatGPT) ----------------
wrapper = st.container()
with wrapper:
    st.markdown('<div class="chat-wrapper">', unsafe_allow_html=True)

    if not st.session_state.messages:
        with st.chat_message("assistant"):
            st.markdown(
                "Hey! 👋 I’m your personal AI mentor.\n\n"
                "1. Fill your **background, goal, and time** in the sidebar.\n"
                "2. Click **Generate / Refresh Roadmap**.\n"
                "3. I’ll create a multi-week learning plan for you.\n\n"
                "You can tweak the details and regenerate anytime."
            )
    else:
        for i, msg in enumerate(st.session_state.messages):
            # First assistant roadmap message gets extra styling
            if msg["role"] == "assistant" and i == 1:
                with st.chat_message("assistant"):
                    st.markdown('<div class="context-card">', unsafe_allow_html=True)
                    st.markdown(msg["content"], unsafe_allow_html=False)
                    st.markdown("</div>", unsafe_allow_html=True)
            else:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"], unsafe_allow_html=False)

    st.markdown("</div>", unsafe_allow_html=True)

# ---------------- Follow-up chat input ----------------
follow_up = st.chat_input("Ask a follow-up question about your roadmap (optional)…")

if follow_up:
    # add user follow-up to chat history
    st.session_state.messages.append({"role": "user", "content": follow_up})

    # Get last assistant roadmap (for context)
    last_roadmap = ""
    for msg in reversed(st.session_state.messages):
        if msg["role"] == "assistant":
            last_roadmap = msg["content"]
            break

    with st.chat_message("assistant"):
        with st.spinner("Thinking about your follow-up..."):
            context_question = (
                "Here is the current roadmap:\n\n"
                f"{last_roadmap}\n\n"
                f"User follow-up question: {follow_up}\n\n"
                "Answer briefly and concretely, referring to the roadmap where helpful."
            )
            # reuse the same model for now; pass context_question as progress param
            answer = generate_roadmap(
                profile,
                goal,
                daily_time,
                progress=context_question,
            )

        st.markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})

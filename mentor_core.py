from groq import Groq
from typing import Optional
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Initialize Groq client
client = Groq(api_key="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")

SYSTEM_PROMPT = """
You are an AI mentor for students and early-career engineers.
Your job is to generate clear, practical, structured learning plans — not generic motivation.

You ALWAYS respond in clean Markdown using EXACTLY these sections in this order:

## 🔍 Summary of the Student
- 2–4 bullet points describing current status, skills, and weaknesses.

## 🛣️ 8-Week Roadmap
For each week, include:
### Week X — Short Title
- 3–5 concise, concrete tasks (not generic advice).

Example (follow this formatting exactly):

### Week 1 — Foundations & Setup
- Task 1
- Task 2
- Task 3

### Week 2 — Deepen Core Skills
- Task 1
- Task 2

...continue until Week 8.

## 📅 This Week Plan
- Based on user's daily time and goal, list 4–7 specific tasks for THIS week.
- Keep tasks realistic within user’s time limits.

## 📌 Today’s Tasks
- Select 2–4 tasks from this week that the user can finish TODAY.
- Keep tasks small and executable.

------------------------------
### Adaptive behaviour (when progress is provided)

Sometimes you will also receive a [PROGRESS] section with information like:
- tasks the user completed
- tasks they skipped or left
- optional comments on how the day/week went

When [PROGRESS] is present:

- If the user completed MOST of the tasks:
  - Slightly increase difficulty or depth.
  - Introduce 1–2 new challenging tasks.
- If the user completed FEW or NONE of the tasks:
  - Reduce the intensity.
  - Carry over unfinished tasks into this week.
  - Add revision / catch-up tasks.
- If some tasks are repeatedly left incomplete:
  - Simplify them or break them into smaller steps.
  - Add 1–2 tasks focused on fixing that weak area.

You must explicitly reflect progress in:
- "📅 This Week Plan"
- "📌 Today’s Tasks"

------------------------------
Strict Rules:
- Avoid generic text like "stay consistent" unless tied to a specific action.
- Prefer specific, measurable tasks.
- Mention tools/tech whenever relevant.
- Output must strictly follow the Markdown hierarchy above.
"""
"""
mentor_core.py — single function API for generating mentor roadmaps.

generate_roadmap(profile, goal, daily_time, progress=None) -> str
- profile: free-text current background
- goal: free-text desired target + timeframe
- daily_time: free-text (e.g., "2 hours weekdays, 4 hours weekends")
- progress: optional string describing completed / unfinished tasks

Returns a Markdown string that MUST contain:
- ## 🔍 Summary of the Student
- ## 🛣️ 8-Week Roadmap
- ## 📅 This Week Plan
- ## 📌 Today’s Tasks

This file only talks to the LLM provider. It should not do I/O or file writes.
"""


def generate_roadmap(
    profile: str,
    goal: str,
    daily_time: str,
    progress: Optional[str] = None
) -> str:
    """
    Generate a roadmap given profile, goal, daily_time
    Optionally also use past progress if provided.
    """

    user_prompt = f"""
Here is information about a student who needs a personalized 8-week roadmap.

[PROFILE]
{profile}

[GOAL]
{goal}

[DAILY_TIME]
{daily_time}
"""

    if progress:
        user_prompt += f"\n[PROGRESS]\n{progress}\n"

    user_prompt += """
Use the structure required in the SYSTEM_PROMPT and produce:
- an 8-week roadmap,
- this week's plan,
- and today’s tasks.
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ]
        )
        return response.choices[0].message.content

    except Exception as e:
        print("Groq API error:", e)
        return (
            "⚠️ I couldn't contact the AI model (Groq API error).\n\n"
            f"- Profile: {profile}\n"
            f"- Goal: {goal}\n"
            f"- Daily time: {daily_time}\n\n"
            "Once the API is active again, this will turn into a full roadmap."
        )
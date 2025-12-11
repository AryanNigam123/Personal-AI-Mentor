from app import extract_today_tasks

def test_extract_today_tasks_basic():
    md = """
## 📌 Today’s Tasks
- Do A
- Do B

## 📅 This Week Plan
- Something else
"""
    tasks = extract_today_tasks(md)
    assert tasks == ["Do A", "Do B"]

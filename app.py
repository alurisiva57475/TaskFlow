from datetime import date, datetime
from pathlib import Path
import csv
import io

import streamlit as st

from taskflow.database import (
    init_db, add_task, get_tasks, update_task, update_task_status,
    delete_task, task_counts
)

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "data" / "taskflow.db"
init_db(DB_PATH)

st.set_page_config(page_title="TaskFlow", page_icon="✅", layout="wide")

st.markdown("""
<style>
    .main .block-container {padding-top: 1.7rem; padding-bottom: 3rem;}
    div[data-testid="stMetric"] {
        background: rgba(120, 120, 120, 0.08);
        border: 1px solid rgba(128, 128, 128, 0.20);
        padding: 14px 16px;
        border-radius: 12px;
    }
    .task-meta {color: #888; font-size: 0.88rem;}
    .overdue {color: #e05b5b; font-weight: 650;}
    .due-today {color: #d69b35; font-weight: 650;}
</style>
""", unsafe_allow_html=True)

st.title("✅ TaskFlow")
st.caption("A simple workspace to plan your studies, projects, and everyday tasks.")

# Sidebar: create task
with st.sidebar:
    st.header("＋ Create a task")
    with st.form("add_task_form", clear_on_submit=True):
        title = st.text_input("Task title", placeholder="e.g. Complete Python assignment")
        category = st.selectbox("Category", ["Study", "Project", "Personal", "Other"])
        priority = st.selectbox("Priority", ["High", "Medium", "Low"], index=1)
        due_date = st.date_input("Due date", value=date.today())
        notes = st.text_area("Notes", placeholder="Add useful details (optional)", height=90)
        submitted = st.form_submit_button("Add task", type="primary", use_container_width=True)
        if submitted:
            if not title.strip():
                st.error("Please enter a task title.")
            else:
                add_task(DB_PATH, title.strip(), category, priority, due_date.isoformat(), notes.strip())
                st.success("Task added.")
                st.rerun()

tasks_all = get_tasks(DB_PATH)
counts = task_counts(DB_PATH)
today = date.today().isoformat()
overdue_count = sum(1 for task in tasks_all if task["status"] != "Completed" and task["due_date"] < today)
due_today_count = sum(1 for task in tasks_all if task["status"] != "Completed" and task["due_date"] == today)
progress = (counts["done"] / counts["all"]) if counts["all"] else 0

# Dashboard summary
st.subheader("Your overview")
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Total tasks", counts["all"])
m2.metric("To do", counts["todo"])
m3.metric("In progress", counts["doing"])
m4.metric("Completed", counts["done"])
m5.metric("Overdue", overdue_count, delta=f"{due_today_count} due today" if due_today_count else None, delta_color="off")

st.write("**Overall progress**")
st.progress(progress, text=f"{round(progress * 100)}% completed")

if overdue_count:
    st.warning(f"You have {overdue_count} overdue task(s). Consider reviewing their deadlines.")
elif counts["all"] and counts["done"] == counts["all"]:
    st.success("All tasks are completed. Great work!")
elif counts["all"] == 0:
    st.info("Your task list is empty. Add your first task using the sidebar.")

st.divider()
st.subheader("Task workspace")

f1, f2, f3 = st.columns([1, 1, 2])
with f1:
    status_filter = st.selectbox("Status", ["All", "To do", "In progress", "Completed"])
with f2:
    category_filter = st.selectbox("Category", ["All", "Study", "Project", "Personal", "Other"])
with f3:
    search = st.text_input("Search", placeholder="Find a task by title or notes")

visible_tasks = tasks_all
if status_filter != "All":
    visible_tasks = [t for t in visible_tasks if t["status"] == status_filter]
if category_filter != "All":
    visible_tasks = [t for t in visible_tasks if t["category"] == category_filter]
if search.strip():
    query = search.casefold()
    visible_tasks = [
        t for t in visible_tasks
        if query in t["title"].casefold() or query in t["notes"].casefold()
    ]

sort_mode = st.radio("Sort tasks", ["Priority", "Due date", "Recently added"], horizontal=True)
if sort_mode == "Due date":
    visible_tasks.sort(key=lambda t: (t["due_date"], t["status"] == "Completed"))
elif sort_mode == "Recently added":
    visible_tasks.sort(key=lambda t: t["created_at"], reverse=True)
else:
    priority_rank = {"High": 0, "Medium": 1, "Low": 2}
    visible_tasks.sort(key=lambda t: (t["status"] == "Completed", priority_rank[t["priority"]], t["due_date"]))

st.caption(f"Showing {len(visible_tasks)} of {len(tasks_all)} task(s)")

if not visible_tasks:
    st.info("No tasks match your filters. Try changing the filters or add a new task.")
else:
    for task in visible_tasks:
        is_overdue = task["status"] != "Completed" and task["due_date"] < today
        is_today = task["status"] != "Completed" and task["due_date"] == today
        with st.container(border=True):
            top_left, top_right = st.columns([5, 2])
            with top_left:
                st.markdown(f"**{task['title']}**")
                due_label = f"Due {task['due_date']}"
                if is_overdue:
                    st.markdown(f'<span class="overdue">Overdue · {due_label}</span>', unsafe_allow_html=True)
                elif is_today:
                    st.markdown(f'<span class="due-today">Due today</span>', unsafe_allow_html=True)
                else:
                    st.caption(due_label)
                st.caption(f"{task['category']}  ·  {task['priority']} priority")
                if task["notes"]:
                    st.write(task["notes"])
            with top_right:
                new_status = st.selectbox(
                    "Task status",
                    ["To do", "In progress", "Completed"],
                    index=["To do", "In progress", "Completed"].index(task["status"]),
                    key=f"status_{task['id']}",
                    label_visibility="collapsed",
                )
                if new_status != task["status"]:
                    update_task_status(DB_PATH, task["id"], new_status)
                    st.rerun()

            with st.expander("Edit task or delete"):
                with st.form(f"edit_{task['id']}"):
                    edit_title = st.text_input("Title", value=task["title"])
                    ec1, ec2 = st.columns(2)
                    with ec1:
                        edit_category = st.selectbox(
                            "Category", ["Study", "Project", "Personal", "Other"],
                            index=["Study", "Project", "Personal", "Other"].index(task["category"]),
                        )
                    with ec2:
                        edit_priority = st.selectbox(
                            "Priority", ["High", "Medium", "Low"],
                            index=["High", "Medium", "Low"].index(task["priority"]),
                        )
                    try:
                        current_due = date.fromisoformat(task["due_date"])
                    except ValueError:
                        current_due = date.today()
                    edit_due = st.date_input("Due date", value=current_due)
                    edit_notes = st.text_area("Notes", value=task["notes"])
                    save_edit = st.form_submit_button("Save changes")
                    if save_edit:
                        if not edit_title.strip():
                            st.error("Task title cannot be empty.")
                        else:
                            update_task(
                                DB_PATH, task["id"], edit_title.strip(), edit_category,
                                edit_priority, edit_due.isoformat(), edit_notes.strip()
                            )
                            st.success("Task updated.")
                            st.rerun()
                if st.button("Delete this task", key=f"delete_{task['id']}"):
                    delete_task(DB_PATH, task["id"])
                    st.rerun()

st.divider()
st.subheader("Export and backup")
if tasks_all:
    buffer = io.StringIO()
    writer = csv.DictWriter(
        buffer,
        fieldnames=["id", "title", "category", "priority", "due_date", "status", "notes", "created_at"]
    )
    writer.writeheader()
    writer.writerows(tasks_all)
    st.download_button(
        "⬇ Download all tasks as CSV",
        data=buffer.getvalue(),
        file_name=f"taskflow_backup_{date.today().isoformat()}.csv",
        mime="text/csv",
        type="primary",
    )
else:
    st.caption("Your CSV backup will be available after you add tasks.")

st.caption("TaskFlow stores your tasks locally in data/taskflow.db. The app does not upload your task data.")

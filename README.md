# TaskFlow — Student Productivity Planner

TaskFlow is a local Streamlit productivity app for organizing study tasks, projects, and personal to-dos.

## Features
- Create tasks with category, priority, due date, and notes
- Edit task details after creation
- Track tasks as To do, In progress, or Completed
- Dashboard metrics and overall completion progress
- Overdue and due-today indicators
- Search by task title or notes
- Filter by status and category
- Sort by priority, due date, or recently added
- Delete tasks
- Export all tasks to CSV for backup
- Store task data locally in SQLite

## Requirements
- Python 3.10+
- Streamlit

## Run on Windows
Open this folder in VS Code and run:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The SQLite database is created automatically at `data/taskflow.db` on first launch.

## Project structure

```text
TaskFlow/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── taskflow/
│   ├── __init__.py
│   └── database.py
└── data/
    └── .gitkeep
```

## Privacy
TaskFlow runs locally. Your tasks are stored in a local SQLite database and are not uploaded by the app.

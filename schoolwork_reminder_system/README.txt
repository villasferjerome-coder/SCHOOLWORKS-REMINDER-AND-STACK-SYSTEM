# Schoolwork Reminder System

A beginner-friendly Python desktop app for managing schoolwork reminders.

## Technology

- Frontend: Tkinter
- Backend: Python functions + SQLite
- Database: SQLite file (`schoolwork.db`)
- External packages: None

## Files

- `frontend.py` - graphical user interface
- `backend.py` - database and data-management functions
- `schoolwork.db` - automatically created database
- `README.txt` - setup guide

## How to run

1. Install Python 3.
2. Put `frontend.py` and `backend.py` in the same folder.
3. Open Command Prompt in that folder.
4. Run:

   python frontend.py

5. The database file will be created automatically after the first launch.

## Features

- Add reminders
- Edit reminders
- Delete reminders
- Mark work as completed
- Search by title, subject, or description
- Set due dates
- Set priority
- Persistent storage using SQLite
- Reminder statistics (including overdue count)
- Color-coded table rows (overdue, due today, high priority, completed)

## Date format

Use:

YYYY-MM-DD

Example:

2026-08-25

## Important

Keep `frontend.py` and `backend.py` in the same folder. The database file `schoolwork.db` is created automatically by the backend.

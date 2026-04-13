# Student Productivity Dashboard

A desktop application built with **PyQt5** that bundles five tools every
student needs into one window.  
This project exists in two versions:

| Version | Branch | Purpose |
|---------|--------|---------|
| **Complete** | `complete` | Fully polished reference implementation (will be provided later) |
| **Teaching** | `main` | Intentionally rough — students improve it |

---

## Table of Contents

1. [What the app does](#what-the-app-does)
2. [Project structure](#project-structure)
3. [Requirements and setup](#requirements-and-setup)
4. [Running the app](#running-the-app)
5. [Two-version explained](#two-version-explained)
6. [Student task map](#student-task-map)
7. [Common questions](#common-questions)
8. [Contributing](#contributing)

---

## What the app does

| Module | What you can do |
|--------|----------------|
| **Dashboard** | Home screen — quick-launch cards for every module |
| **Todo List** | Add, complete, and delete tasks; set priority (High / Medium / Low) |
| **File Explorer** | Browse your filesystem; open text files directly in the editor |
| **Pomodoro Timer** | 25-minute focus sessions with automatic short and long breaks |
| **Text Editor** | Open, edit, and save plain-text files with basic formatting tools |

Navigation is always visible in the left sidebar — click any item to switch
modules instantly. The Explorer and Editor are linked: double-clicking a
text file in the Explorer opens it straight in the Editor.

---

## Project structure

```
student_dashboard/
│
├── app.py                  # Entry point — run this file
├── main_window.py          # Top-level window, sidebar, page routing
│
├── shared/
│   ├── __init__.py
│   ├── theme.py            # Colour palette, font sizes, shared QSS helpers
│   └── widgets.py          # Reusable widgets (Card, Badge, AccentButton …)
│
└── modules/
    ├── __init__.py
    ├── dashboard/
    │   ├── __init__.py
    │   └── dashboard_widget.py
    ├── todo/
    │   ├── __init__.py
    │   ├── todo_widget.py
    │   └── tasks.json          # Auto-created on first run
    ├── explorer/
    │   ├── __init__.py
    │   └── explorer_widget.py
    ├── pomodoro/
    │   ├── __init__.py
    │   └── pomodoro_widget.py
    └── editor/
        ├── __init__.py
        └── editor_widget.py
```

### Why are there `__init__.py` files everywhere?

Python needs them to treat each folder as a **package** so that imports like
`from modules.todo.todo_widget import TodoWidget` resolve correctly.  
The files are intentionally empty — their presence is what matters, not their
content.

### What is `__pycache__`?

Python automatically compiles every `.py` file to bytecode the first time it
is imported, and caches the result in a `__pycache__` folder next to the
source file.  These folders are generated at runtime and are **not** part of
the project source.  They are safe to delete at any time — Python will
recreate them on the next run.  
Create add the following lines to your `.gitignore` at root 
so they never appear in commits:

```
__pycache__/
*.pyc
*.pyo
```

---

## Requirements and Setup

Before starting, ensure you have the following installed on your system:

* **Git**: To clone the project ([Download](https://git-scm.com/downloads)).
* **Python 3.9 or newer**: ([Download](https://www.python.org/downloads/)). 
    * **CRITICAL FOR WINDOWS:** During installation, ensure you check the box that says **"Add Python to PATH"**.

### 1 — Clone the Repository
Open your terminal (PowerShell, Command Prompt, or Terminal) and run:
```bash
git clone [https://github.com/shin-102/pyqt-student-dashboard.git](https://github.com/shin-102/pyqt-student-dashboard.git)
cd student-dashboard
```

### 2 — Choose Your Installation Method

You can install the dependencies directly to your system or use a virtual environment (recommended to keep your project isolated).

#### Option A: Virtual Environment (Recommended)
This creates a "bubble" for your project dependencies.

**Windows:**
If you use PowerShell and get an error about "scripts being disabled," run: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` before activating.
```bash
# Create the environment
python -m venv .venv

# Activate it
.venv\Scripts\activate

# Install PyQt5
pip install PyQt5
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install PyQt5
```

#### Option B: Direct Installation
If you prefer not to use a virtual environment, simply run:
```bash
# Windows
pip install PyQt5

# macOS / Linux
pip3 install PyQt5
```

---

## Running the App

1.  Open your terminal in the project folder.
2.  If you used a virtual environment, ensure it is active (you should see `(.venv)` in your prompt).
3.  Launch the app:
```bash
# Windows
python app.py

# macOS / Linux
python3 app.py
```

> **Windows Tip:** If the `python` command isn't recognized, try using `py app.py`.

---

## Project Details
* **Window Size:** 1000 × 680 px (resizable down to 780 × 520 px).
* **Auto-save:** Tasks are saved to `modules/todo/tasks.json` automatically.

---

## Two-version explained

### `complete` branch — the target

Every module is fully implemented and styled:

- Gradient banner, 2-column card grid with hover animations on the Dashboard
- Per-row custom widgets with coloured priority badges and checkboxes on the Todo list
- Metadata panel, file-type icons, and smart "Open in Editor" in the Explorer
- Circular progress ring and correct session/phase logic in the Pomodoro timer
- Formatting toolbar, syntax highlighting, word count, and unsaved indicator in the Editor

### `main` branch — the teaching version

The app still **runs without crashing** and every screen is reachable, but each
module has visible gaps for students to fix.  Some gaps are purely cosmetic
(poor spacing, missing colours), some are small logical bugs, and some are
missing features that need to be added from scratch.

A full list of what was intentionally degraded in each file, and why, is
documented in comments inside every teaching-version source file.  Every
comment that starts with `# TODO` marks an improvement opportunity, and every
comment that starts with `# BUG` marks a small logic error to fix.

---

## Student task map

Each student, of each team, owns **one module**.  Their changes must be visible in the running
app so parents and reviewers can see the improvement clearly.

---

### 🏠 Dashboard — `modules/dashboard/dashboard_widget.py`

| # | Task | Visible result |
|---|------|---------------|
| 1 | Change the four module cards from a vertical list to a `QGridLayout` (2 columns) | Cards fill the screen side-by-side |
| 2 | Replace the flat grey banner with a `qlineargradient` background, tagline text, and a large emoji | Colourful branded header |
| 3 | Implement `enterEvent` / `leaveEvent` on `ModuleCard` to change background on hover | Cards respond to the mouse |
| 4 | Give each card its own accent colour (purple / green / orange / pink) | Visual distinction between modules |
| 5 | Read `tasks.json` and display the active task count on the Todo card | Live number updates |
| 6 | Add a right-aligned `"→ Open"` label to each card | Users know the cards are clickable |

---

### 📋 Todo List — `modules/todo/todo_widget.py`

| # | Task | Visible result |
|---|------|---------------|
| 1 | Replace plain `QListWidgetItem` text with a custom `TaskItem` widget that has a checkbox, text label, and delete button | Per-row interactive controls |
| 2 | Add a coloured `Badge` widget showing "🔴 High", "🟡 Medium", or "🟢 Low" | Colour-coded priority on every row |
| 3 | Apply `QFont.setStrikeOut(True)` to completed tasks | Done tasks look visually crossed out |
| 4 | Add "All / Active / Done" filter buttons above the list | Users can narrow the view |
| 5 | Add a "Clear Completed" button that removes all done tasks at once | One-click cleanup |
| 6 | Move the task counter into the page header ("3 active / 5 total") | Count is always visible |

---

### 📂 File Explorer — `modules/explorer/explorer_widget.py`

| # | Task | Visible result |
|---|------|---------------|
| 1 | Update `path_lbl` inside `_on_select` and `_on_double_click` to show the current path | Path bar reflects where you are |
| 2 | Add "↑ Up" and "🏠 Home" buttons and wire them to navigate the tree | Keyboard-free folder navigation |
| 3 | Disable the "Open in Editor" button when `os.path.isdir(selected_path)` is true | Button only active for files |
| 4 | Replace the single `SubtleLabel` with metadata rows (type, size, modified date) | Rich file info on selection |
| 5 | Show a different emoji icon per file extension (🐍 `.py`, 📊 `.csv`, 📝 `.txt` …) | Scannable file list |
| 6 | Call `tree.setSortingEnabled(True)` and `tree.hideColumn(2)` to hide the redundant Type column | Cleaner, sortable tree |

---

### 🍅 Pomodoro Timer — `modules/pomodoro/pomodoro_widget.py`

| # | Task | Visible result |
|---|------|---------------|
| 1 | **Fix bug** — change `_reset()` to use `self._total_secs` so resetting during a break shows the correct time (not 25:00) | Reset works in every phase |
| 2 | **Fix bug** — add `self._timer.stop()` at the top of `_switch_phase()` so switching phase stops the active countdown | No phantom ticking after switching |
| 3 | **Fix bug** — replace `session_count` with `self._sessions_done` in `_session_complete()` so minutes update correctly | Minutes Focused counter works |
| 4 | Write a `_style_phase_buttons()` method that highlights the active phase button with the accent colour | Selected phase is obvious |
| 5 | Replace the plain `QLabel` time display with a `RingWidget` that draws a `QPainter` arc for progress | Circular countdown ring |
| 6 | Change `time_lbl` colour per phase inside `_refresh_ui()` (accent / green / orange) | Visual phase distinction |

---

### ✏️ Text Editor — `modules/editor/editor_widget.py`

| # | Task | Visible result |
|---|------|---------------|
| 1 | **Fix bug** — add `if self._current_file:` at the top of `_save_file()` and write directly without a dialog | Ctrl+S saves in place |
| 2 | Add a toolbar `QFrame` with `FormatButton` widgets for Bold, Italic, and Underline | Formatting buttons appear above the editor |
| 3 | Connect `textChanged` to a function that counts `toPlainText().split()` and updates a status label | Live word and line count |
| 4 | Add a `QLabel("● Unsaved")` in the header that shows on edits and hides after save | Unsaved state is always visible |
| 5 | Set `os.path.basename(self._current_file)` as the file-name label in the header | Users see which file is open |
| 6 | Set `font-family: 'Consolas', monospace` and `padding: 16px` on the `QTextEdit` stylesheet | Editor looks and feels like a real editor |

---

## Common questions

**Where is my task data stored?**  
In `modules/todo/tasks.json`.  The file is created automatically on first run.
You can delete it to reset to the sample tasks, or edit it directly — it is
plain JSON.

**The app won't start — "No module named PyQt5"**  
Your virtual environment is probably not active.  Run
`source .venv/bin/activate` (macOS/Linux) or `.venv\Scripts\activate`
(Windows), then try again.

**Can I add a new module?**  
Yes.  Create a new folder under `modules/`, add an `__init__.py`, write your
widget class, then import it in `main_window.py` and add it to the
`QStackedWidget` and sidebar `NAV_ITEMS` list.

---

## Contributing

1. Work only in your assigned module file.
2. Do not change `shared/theme.py` or `shared/widgets.py` without discussing
   it with the group — those files affect every module.
3. Test that the app launches and all five screens are reachable before
   committing.
4. Use descriptive commit messages: `"todo: add priority badge to task rows"`
   rather than `"changes"`.

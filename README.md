# College Student Management System

A role-based college administration and attendance management web application built with Django. The system provides separate HOD, staff, and student workflows for maintaining academic records and recording subject-wise attendance.

## Overview

The application centralizes basic academic administration and attendance tracking.

- **HOD:** manages courses, staff accounts, student accounts, and subject assignments.
- **Staff:** accesses assigned subjects, selects an academic session, retrieves enrolled students, and records attendance.
- **Student:** views attendance statistics and subject-wise attendance history for their own academic session.

The project demonstrates custom Django authentication, role-based view authorization, relational data modelling, server-rendered templates, asynchronous browser requests, database integrity constraints, and automated tests.

## Features

### Authentication and access control

- Custom Django user model with HOD, Staff, and Student account types.
- Login using username and password.
- Role-specific redirects and protected application views.
- Staff profile creation when a staff account is created.
- CSRF protection on form submissions and asynchronous attendance requests.
- Logout through a POST request.

The HOD account is created using Django's `createsuperuser` command. The custom user model defaults to the HOD role.

### HOD administration

- Dashboard totals for students, staff, courses, and subjects.
- Create and delete courses.
- Create staff accounts and manage staff records.
- Create student accounts with name, username, email, address, gender, course, academic session, and optional profile image.
- Create subjects and assign each subject to a course and a staff member.
- Manage records through dedicated pages.
- Manage academic session dates through Django Admin.

### Staff dashboard and attendance

- View subjects assigned to the logged-in staff member.
- View student totals for courses associated with assigned subjects.
- View the number of attendance sessions recorded for assigned subjects.
- Select an assigned subject and an academic session.
- Retrieve only students enrolled in the selected subject's course and session.
- Mark each student Present or Absent.
- Record attendance for a date within the selected academic session.
- Prevent duplicate attendance sessions for the same subject, academic session, and date.
- Validate that submitted students belong to the selected subject's course and session.
- Save an attendance session and its student reports atomically.

Checked students are recorded as Present; unchecked students are recorded as Absent.

### Student dashboard and attendance history

- Student-specific dashboard and navigation.
- Dashboard totals for attendance records, days present, days absent, and subjects associated with the student's course.
- Select a subject and date range to view attendance history.
- Date-range filtering is applied to the selected student's records.
- Attendance history is restricted to the student's own academic session and enrolled course.
- Clear feedback when no attendance records match the selected range.

## Application Workflow

1. Create an HOD account with `python manage.py createsuperuser`.
2. Sign in using the HOD username and password.
3. Add courses through the HOD dashboard.
4. Create academic session records through Django Admin at `/admin/`.
5. Create staff accounts.
6. Add students and assign each student to a course and academic session.
7. Create subjects and assign each subject to a course and a staff member.
8. Staff sign in, select an assigned subject and academic session, retrieve the enrolled students, and record attendance.
9. Students sign in to view their dashboard and attendance history.

## Technology Stack

| Area | Technology |
|---|---|
| Language | Python 3.12+ |
| Backend framework | Django 6.0 |
| Frontend | Django Templates, HTML, CSS, JavaScript |
| UI framework | Bootstrap 5 |
| Icons | Font Awesome |
| Database | SQLite |
| Asynchronous requests | Fetch API |
| Image handling | Pillow |
| Forms integration | django-crispy-forms, crispy-bootstrap5 |
| Automated testing | Django TestCase |
| CI | GitHub Actions |

Bootstrap and Font Awesome are loaded from external CDNs.

## Data Model

The application defines these models in `academics/models.py`:

| Model | Purpose |
|---|---|
| `CustomUser` | Authentication account with HOD, Staff, or Student role |
| `SessionYear` | Academic session start and end dates |
| `Course` | Academic course |
| `Subject` | Subject linked to a course and assigned staff account |
| `Staff` | Staff profile linked one-to-one with a user |
| `Student` | Student profile linked to a user, course, and academic session |
| `Attendance` | Attendance event for a subject, session, and date |
| `AttendanceReport` | Individual student's Present/Absent status for an attendance event |

### Data integrity rules

- Course names are unique.
- A subject name can occur only once within the same course.
- The application subject-assignment workflow accepts active Staff accounts and validates the selected role on the server.
- A student is linked to one course and one academic session.
- Courses and academic sessions cannot be deleted while students depend on them.
- An attendance event is unique per subject, academic session, and date.
- A student can have only one attendance report per attendance event.
- Attendance dates must fall within the selected academic session.

## Project Structure

```text
sms/
├── .github/
│   └── workflows/
│       └── django-checks.yml
├── academics/
│   ├── migrations/
│   ├── templates/
│   │   └── academics/
│   │       ├── base.html
│   │       ├── login.html
│   │       ├── admin_home.html
│   │       ├── staff_home.html
│   │       ├── student_home.html
│   │       ├── add_course.html
│   │       ├── add_staff.html
│   │       ├── add_student.html
│   │       ├── add_subject.html
│   │       ├── take_attendance.html
│   │       └── student_view_attendance.html
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── tests.py
│   └── views.py
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── .env.example
├── .gitignore
├── manage.py
└── requirements.txt
```

The Python application package is `academics`. Its Django app label remains `core` to preserve the existing migration history and database table names during this refactor.

## Getting Started

### Prerequisites

- Python 3.12 or later
- pip
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Altafahammad-01/sms.git
cd sms
```

### 2. Create and activate a virtual environment

**Linux / macOS**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the example file:

```bash
cp .env.example .env
```

Generate a new Django secret key:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Replace the placeholder value of `DJANGO_SECRET_KEY` in `.env` with the generated key. Keep the real `.env` file out of version control.

Load the variables into the current terminal session:

```bash
set -a
source .env
set +a
```

The settings module reads environment variables directly; it does not automatically load `.env`.

### 5. Apply migrations

```bash
python manage.py migrate
```

### 6. Create the HOD account

```bash
python manage.py createsuperuser
```

The custom user model defaults to the HOD role for this account.

### 7. Run the development server

```bash
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) and sign in with the HOD username and password.

### 8. Configure academic data

Open [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/) and create at least one academic session before adding students. Then use the HOD dashboard to create courses, staff, students, and subjects.

## Running Tests and Checks

Run Django's system checks:

```bash
python manage.py check
```

Check that model changes are represented by migrations:

```bash
python manage.py makemigrations --check --dry-run
```

Run the automated test suite:

```bash
python manage.py test
```

The test suite covers role restrictions, student dashboard statistics, date-filtered attendance history, staff student lookup, attendance creation, duplicate attendance prevention, course/session validation, and POST-only deletion.

A GitHub Actions workflow runs Django checks, migration-state checks, and tests on pushes and pull requests to `main`.

## Configuration

- **Database:** SQLite, stored in `db.sqlite3`.
- **Secret key:** required through `DJANGO_SECRET_KEY`.
- **Debug mode:** controlled by `DJANGO_DEBUG`; defaults to `True` for local development.
- **Allowed hosts:** comma-separated through `DJANGO_ALLOWED_HOSTS`.
- **Time zone:** `Asia/Kolkata`.
- **Media uploads:** student profile images are stored under `media/profile_pic/`.
- **Static files:** Django static settings are configured in `config/settings.py`.

## Current Limitations

This is an academic project and is not yet a production-ready college information system.

- The application does not currently provide edit/update screens for existing courses, staff, students, or subjects.
- Academic session creation and maintenance are performed through Django Admin rather than a dedicated HOD page.
- Password reset, password change, and account recovery workflows are not implemented.
- Student profile image upload still needs explicit file-size and image-validation policies.
- The interface does not yet include pagination, search, bulk import, or report export.
- Attendance corrections and reopening an already-recorded attendance session are not supported; duplicate sessions are rejected.
- SQLite is suitable for this project's local academic use, but a production deployment should evaluate a managed database, backups, and concurrency requirements.
- Production deployment still requires HTTPS, secure cookie settings, production static/media storage, logging, monitoring, backups, and a deployment-specific Django security review.

**Secret-key history note:** an earlier version of the repository contained a hard-coded development secret key. The current settings no longer contain that value, but deleting it from the latest file does not remove it from previous Git commits. Treat the old key as exposed, generate a new key for every deployment, and consider cleaning the repository history before deploying.

## Future Improvements

- Add update workflows for academic records and student/staff profiles.
- Add password reset and secure account recovery.
- Add attendance correction with an auditable change history.
- Add student search, pagination, bulk import, and CSV/PDF report export.
- Add configurable attendance percentage summaries and low-attendance alerts.
- Add stronger upload validation and storage controls.
- Expand automated tests for all role-specific CRUD and edge cases.
- Add production settings, deployment documentation, and database backup procedures.

## Project Information

- **Project:** College Student Management System
- **Type:** Academic web application
- **Domain:** College administration and attendance management
- **Backend:** Python, Django
- **Database:** SQLite

---

The project provides a practical implementation of role-based Django application design, academic record management, relational database constraints, and a validated attendance workflow.

# College Student Management System

### A Django-based college management and attendance application

A web application with separate interfaces for administrators (HOD), staff, and students. It combines basic academic record management with attendance workflows using Django and SQLite.

## Overview

The application is organised around three user roles:

- **HOD / Administrator** — manages courses, staff, students, and subjects, and views summary counts on the admin dashboard.
- **Staff** — views assigned subjects, sees related student and attendance counts, and records attendance for students in a selected course and academic session.
- **Student** — accesses a student home page and a page intended for viewing attendance records.

The project uses Django authentication with a custom user model and stores application data in SQLite.

## Features

### Role-based accounts and login

- Custom Django user model with HOD, Staff, and Student user types.
- Login and logout views.
- Redirects users to a role-specific home page after successful login.
- Staff profile records are created through a Django post-save signal when a staff account is created.

### HOD / Administrator

- Dashboard summary showing the number of students, staff, courses, and subjects.
- Add and delete courses.
- Add and delete staff accounts.
- Add and delete student accounts.
- Create subjects and associate each subject with a course and a staff member.
- View existing course, staff, student, and subject records in management tables.

### Staff

- Staff dashboard showing the subjects assigned to the logged-in staff member.
- Displays student counts for courses associated with the staff member's subjects.
- Displays the number of attendance records associated with those subjects.
- Selects a subject and academic session to retrieve the corresponding students.
- Marks students as present or absent using checkboxes.
- Saves attendance against a selected date, subject, and session.

### Student

- Student-specific home page.
- Subject selection on the attendance page, limited to subjects associated with the student's course.
- Attendance results are presented with dates and Present / Absent status.

> The student attendance form currently displays start-date and end-date fields, but the view does not yet apply those dates to the database query. See **Current Limitations** below.

## Application Workflow

1. An administrator signs in and creates courses, staff accounts, student accounts, and subjects.
2. Each subject is linked to a course and a staff member.
3. Staff members sign in and select one of their assigned subjects and an academic session.
4. The application retrieves students belonging to the selected subject's course and session.
5. Staff mark attendance and submit the attendance data.
6. Attendance records are stored and can be viewed from the student attendance page.

## Technology Stack

| Area | Technology |
|---|---|
| Backend | Python, Django |
| Frontend | Django Templates, HTML, CSS, JavaScript |
| UI framework | Bootstrap 5 |
| Icons | Font Awesome |
| Database | SQLite |
| Asynchronous requests | Fetch API |
| Form styling integration | django-crispy-forms, crispy-bootstrap5 |

Bootstrap and Font Awesome are loaded from CDN links in the base template.

## Project Structure

```text
sms/
├── core/
│   ├── migrations/
│   ├── templates/
│   │   └── core/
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
├── school_project/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── .gitignore
└── manage.py
```

## Data Model

The main application entities are:

| Model | Purpose |
|---|---|
| CustomUser | Authentication account with a user type identifying HOD, Staff, or Student |
| SessionYear | Stores the start and end dates of an academic session |
| Course | Represents an academic course |
| Subject | Represents a subject linked to a course and an assigned staff account |
| Staff | Stores staff-specific profile information linked to a user account |
| Student | Stores student profile information, course, academic session, and optional profile image |
| Attendance | Stores an attendance event for a subject, date, and academic session |
| AttendanceReport | Stores an individual student's present/absent status for an attendance event |

### Relationships

- A CustomUser account can have a related Staff or Student profile.
- A course can have multiple subjects and students.
- A subject belongs to one course and is assigned to one staff account.
- An attendance record belongs to a subject and an academic session.
- Each attendance report connects one student to one attendance record and stores a Boolean attendance status.

## Getting Started

### Prerequisites

- Python 3.12 or later
- pip
- Git

The project settings identify Django 6.0. Install a compatible Django release and the supporting packages listed below.

### 1. Clone the repository

```bash
git clone https://github.com/Altafahammad-01/sms.git
cd sms
```

### 2. Create and activate a virtual environment

Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows:

```powershell
py -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install "Django>=6.0,<6.1" django-crispy-forms crispy-bootstrap5 Pillow
```

### 4. Apply database migrations

```bash
python manage.py migrate
```

### 5. Create an administrator account

```bash
python manage.py createsuperuser
```

The custom user model defaults to user type 1 (HOD). Use the account to sign in to the application.

### 6. Start the development server

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

## Initial Data Setup

After signing in as an administrator:

1. Create the academic courses.
2. Create staff accounts.
3. Create student accounts and assign each student a course and academic session.
4. Create subjects and assign each subject to a course and staff member.
5. Sign in using a staff account to access the attendance workflow.

Academic session records are required when creating students and recording attendance. Create the required SessionYear entries through the Django admin interface at /admin/.

## Configuration Notes

- The default database is SQLite, stored in db.sqlite3.
- Uploaded student profile images use the profile_pic/ media upload directory.
- The project configures media and static file paths in Django settings.
- The base template loads Bootstrap 5 and Font Awesome from external CDNs.

## Current Limitations

This README describes the repository as it currently exists. The following items should be addressed before treating the application as production-ready:

- **Access control:** Several application views do not enforce authentication or role-based permissions at the view level. Hiding navigation links is not a security boundary.
- **Student dashboard data:** The student home view currently renders the template without supplying the attendance totals and subject data expected by that template.
- **Attendance date filtering:** The student attendance form accepts a start date and end date, but the corresponding view currently does not use them to filter attendance records.
- **Attendance endpoint validation:** The attendance retrieval and save endpoints need stronger input validation, authorization checks, and protection against invalid or duplicate submissions.
- **CSRF handling:** The AJAX attendance endpoints are marked CSRF-exempt. A production implementation should use Django's CSRF protection instead.
- **Data integrity:** Deletion and relationship handling should be reviewed to avoid unintended loss of linked academic and attendance records.
- **Automated tests:** The current core/tests.py file does not contain a meaningful automated test suite.
- **Dependency management:** A pinned dependency file such as requirements.txt is not currently included.
- **Deployment security:** The current settings contain development configuration and should not be deployed as-is. Use environment variables for secrets, disable debug mode, configure allowed hosts, and follow Django's deployment checklist. If a real secret key has ever been committed, rotate it.

## Potential Improvements

- Enforce role-based access control on every protected view.
- Complete the student dashboard with attendance totals, subject information, and attendance percentage.
- Implement actual date-range filtering and attendance summaries.
- Add update/edit operations for courses, staff, students, and subjects.
- Add validation for attendance dates, student membership, sessions, and duplicate attendance.
- Replace CSRF-exempt endpoints with CSRF-protected requests.
- Add automated tests for authentication, permissions, academic records, and attendance workflows.
- Add pagination and search to management tables.
- Add a dependency lock or requirements file and environment-based settings.
- Improve responsive layouts, accessibility, and error handling.

## Project Information

- **Project:** College Student Management System
- **Category:** Academic Project
- **Domain:** Web Application Development
- **Backend:** Django
- **Database:** SQLite

---

This project demonstrates the fundamentals of Django application structure, custom authentication, relational data modelling, role-oriented interfaces, and attendance management workflows.

# College Student Management System

A Django-based web application for managing core college records and recording student attendance. The system provides separate interfaces for HOD/administrators, staff members, and students, with academic data stored in a relational SQLite database.

## Overview

The application brings together basic academic administration and subject-wise attendance workflows.

- **HOD / Administrator:** manages courses, staff accounts, student accounts, and subject assignments.
- **Staff:** views assigned subjects, selects an academic session, retrieves the students enrolled in the subject's course, and records attendance.
- **Student:** accesses a student interface and can view attendance records for subjects associated with their course.

The project is an academic Django application demonstrating custom user modelling, relational data management, server-rendered pages, and asynchronous attendance operations.

## Features

### 1. User accounts and login

- Custom Django user model with three account types: HOD, Staff, and Student.
- Login and logout functionality using Django authentication.
- Redirects authenticated users to the interface associated with their account type.
- Automatically creates a staff profile when a Staff account is created.
- HOD accounts can be created through Django's `createsuperuser` command; the custom user model defaults to the HOD account type.

**Login uses the account username and password.** The login form's username input is named `email` internally, but authentication is performed against the username field.

### 2. HOD / Administrator interface

- Dashboard with summary counts for students, staff, courses, and subjects.
- Add and delete academic courses.
- Create staff accounts with basic profile information.
- Create student accounts with name, username, email, address, gender, course, academic session, and optional profile image.
- Create subjects and associate each subject with a course and a staff account.
- View existing course, staff, student, and subject records in management tables.

### 3. Staff interface

- Staff dashboard showing assigned subjects.
- Displays the number of students across courses associated with the staff member's assigned subjects.
- Displays the number of attendance entries recorded for those subjects.
- Select an assigned subject and an academic session.
- Fetches students enrolled in the selected subject's course and session through an asynchronous request.
- Presents students as checkboxes to record attendance.
- Saves attendance against the selected subject, session, and date.
- Checked students are saved as Present; unchecked students are saved as Absent.

### 4. Student interface

- Student-specific navigation and dashboard page.
- Lists subjects associated with the student's course on the attendance page.
- Allows a student to select a subject and view their recorded Present/Absent attendance entries with attendance dates.

The student dashboard template contains cards for attendance totals and subject counts, but the current view does not provide the required context data. Those values are therefore not implemented as working dashboard statistics yet.

## Application Workflow

1. Create an HOD account and sign in.
2. Add the academic courses.
3. Create academic session records through Django Admin at `/admin/`.
4. Create staff accounts.
5. Create student accounts and assign each student to a course and session.
6. Create subjects, linking each subject to a course and a staff account.
7. A staff member signs in, selects an assigned subject and academic session, and fetches the matching students.
8. The staff member selects the attendance date, marks students present or absent, and submits the attendance.
9. Students can sign in and view their attendance records by subject.

## Technology Stack

| Area | Technology |
|---|---|
| Language | Python |
| Backend framework | Django 6.0 |
| Frontend | Django Templates, HTML, CSS, JavaScript |
| UI framework | Bootstrap 5 |
| Icons | Font Awesome |
| Database | SQLite |
| Asynchronous requests | Fetch API |
| Form integration | django-crispy-forms, crispy-bootstrap5 |
| Image handling | Pillow |

Bootstrap and Font Awesome are loaded from external CDNs in the base template.

## Data Model

The application defines the following models in `core/models.py`:

| Model | Responsibility |
|---|---|
| `CustomUser` | Authentication account with an HOD, Staff, or Student user type |
| `SessionYear` | Start and end dates for an academic session |
| `Course` | Academic course information |
| `Subject` | Subject associated with a course and an assigned staff user |
| `Staff` | Staff profile linked one-to-one with a user account |
| `Student` | Student profile, including course, academic session, address, gender, and optional profile image |
| `Attendance` | Attendance event associated with a subject, date, and academic session |
| `AttendanceReport` | Individual student's attendance status for an attendance event |

### Main relationships

- A Staff profile and a Student profile each reference a user account.
- A course can be associated with multiple subjects and students.
- Each subject references one course and one staff user.
- An attendance event references one subject and one academic session.
- Attendance reports connect individual students to an attendance event and store a Boolean Present/Absent status.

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

## Getting Started

### Prerequisites

- Python 3.12 or a version supported by Django 6.0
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

**Windows**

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

The custom user model defaults to user type `1` (HOD). Use this account to sign in to the application.

### 6. Run the development server

```bash
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in a browser.

## Initial Data Setup

Before using the attendance workflow:

1. Sign in with the HOD account.
2. Add one or more courses.
3. Open Django Admin at [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/) and create the required academic session records.
4. Add staff accounts from the HOD interface.
5. Add students and assign each student to a course and academic session.
6. Add subjects and assign each subject to a course and staff member.
7. Sign in as a staff member to record attendance for an assigned subject.

## Configuration and Storage

- The default database is SQLite, configured in `school_project/settings.py`.
- The database file is created as `db.sqlite3` when migrations are applied.
- Student profile images are uploaded under the `profile_pic/` media directory.
- Django media and static paths are configured in the project settings.
- Bootstrap and Font Awesome assets are loaded from external CDN URLs.

## Current Limitations and Security Considerations

This section reflects the current repository implementation. The application should be treated as an academic project/development build, not as a production-ready college management system.

- **View authorization is incomplete:** most application views do not enforce login and role permissions at the view level. Role-specific navigation in templates is not a security boundary.
- **Student dashboard is incomplete:** the student home view renders the page without calculating or passing the attendance totals and subject data expected by the template.
- **Date-range filtering is not implemented:** the student attendance form accepts start and end dates, but the view currently retrieves records by student and subject without applying those dates.
- **Attendance endpoints need hardening:** the student-fetch and attendance-save endpoints are CSRF-exempt and do not perform sufficient authorization or input validation.
- **Attendance integrity checks are missing:** the save endpoint does not prevent duplicate attendance events or verify that every submitted student belongs to the selected course and session.
- **Attendance request handling is basic:** invalid IDs or malformed submitted data may cause server errors; robust error handling and transactional writes are needed.
- **Automated tests are absent:** `core/tests.py` currently contains no meaningful test cases.
- **Dependency file is missing:** the repository does not include a `requirements.txt` or lock file.
- **Development settings must not be deployed:** `DEBUG` is enabled, `ALLOWED_HOSTS` is empty, and the Django secret key is hard-coded in the tracked settings file. Rotate that key and move secrets into environment variables before any deployment. Follow Django's deployment checklist.
- **Data deletion needs review:** related records use a mixture of cascade and non-cascade deletion rules; deletion workflows should be tested to avoid integrity errors or unintended data loss.
- **Student form validation needs attention:** the current gender form values do not match the one-character values defined by the model choices.

## Potential Improvements

- Add authentication and role-based authorization decorators or mixins to every protected view and endpoint.
- Complete the student dashboard with attendance totals, present/absent counts, subject information, and attendance percentages.
- Implement start-date and end-date filtering for student attendance history.
- Validate attendance submissions against the logged-in staff member's assigned subjects, course, academic session, and student enrolments.
- Enforce one attendance event per subject/session/date as appropriate and prevent duplicate reports.
- Remove CSRF exemptions and use Django's standard CSRF protection for asynchronous requests.
- Use database transactions for attendance creation and report insertion.
- Add edit/update operations and safer confirmation flows for academic records.
- Add automated tests for authentication, permissions, CRUD operations, and attendance workflows.
- Add pagination, search, and form validation to management pages.
- Add a `requirements.txt` file and environment-based settings.
- Improve accessibility, responsive behaviour, and user-facing error handling.

## Project Information

- **Project:** College Student Management System
- **Type:** Academic web application
- **Domain:** College administration and attendance management
- **Backend:** Python, Django
- **Database:** SQLite

---

The project demonstrates Django fundamentals including a custom authentication model, relational database design, role-specific interfaces, academic record management, and an attendance workflow using asynchronous browser requests.

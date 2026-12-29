import json
from functools import wraps

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST

from .models import (
    Attendance,
    AttendanceReport,
    Course,
    CustomUser,
    SessionYear,
    Staff,
    Student,
    Subject,
)


def _posted_object(model, raw_id, **filters):
    """Return a model instance for a posted integer ID, or None for invalid input."""
    try:
        object_id = int(raw_id)
    except (TypeError, ValueError):
        return None
    return model.objects.filter(pk=object_id, **filters).first()


def role_required(*allowed_roles):
    """Require an authenticated user with one of the supplied account types."""
    def decorator(view_func):
        @wraps(view_func)
        @login_required(login_url="login_page")
        def wrapped(request, *args, **kwargs):
            if str(request.user.user_type) not in allowed_roles:
                return HttpResponseForbidden("You do not have permission to access this page.")
            return view_func(request, *args, **kwargs)
        return wrapped
    return decorator


def login_page(request):
    if request.user.is_authenticated:
        return redirect("admin_home" if request.user.user_type == "1"
                        else "staff_home" if request.user.user_type == "2"
                        else "student_home")
    return render(request, "academics/login.html")


@require_POST
def do_login(request):
    username = request.POST.get("username", "").strip()
    password = request.POST.get("password", "")
    user = authenticate(request, username=username, password=password)

    if user is None:
        messages.error(request, "Invalid username or password.")
        return redirect("login_page")

    login(request, user)
    if user.user_type == "1":
        return redirect("admin_home")
    if user.user_type == "2":
        return redirect("staff_home")
    if user.user_type == "3":
        return redirect("student_home")

    logout(request)
    messages.error(request, "This account has an invalid role.")
    return redirect("login_page")


@login_required(login_url="login_page")
@require_POST
def user_logout(request):
    logout(request)
    return redirect("login_page")


@role_required("1")
def admin_home(request):
    context = {
        "student_count": Student.objects.count(),
        "staff_count": Staff.objects.count(),
        "course_count": Course.objects.count(),
        "subject_count": Subject.objects.count(),
    }
    return render(request, "academics/admin_home.html", context)


@role_required("2")
def staff_home(request):
    subjects = Subject.objects.filter(staff=request.user).select_related("course")
    course_ids = subjects.values_list("course_id", flat=True)
    context = {
        "students_count": Student.objects.filter(course_id__in=course_ids).count(),
        "attendance_count": Attendance.objects.filter(subject__in=subjects).count(),
        "subjects": subjects,
    }
    return render(request, "academics/staff_home.html", context)


@role_required("3")
def student_home(request):
    student = get_object_or_404(Student, admin=request.user)
    reports = AttendanceReport.objects.filter(student=student)
    subjects = Subject.objects.filter(course=student.course)
    context = {
        "total_attendance": reports.count(),
        "present_attendance": reports.filter(status=True).count(),
        "absent_attendance": reports.filter(status=False).count(),
        "subjects": subjects,
    }
    return render(request, "academics/student_home.html", context)


@role_required("1")
def add_course(request):
    return render(request, "academics/add_course.html", {"courses": Course.objects.all()})


@role_required("1")
@require_POST
def add_course_save(request):
    name = request.POST.get("course", "").strip()
    if not name:
        messages.error(request, "Course name is required.")
    else:
        try:
            Course.objects.create(name=name)
            messages.success(request, "Course added successfully.")
        except IntegrityError:
            messages.error(request, "A course with that name already exists.")
    return redirect("add_course")


@role_required("1")
@require_POST
def delete_course(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    try:
        course.delete()
        messages.success(request, "Course deleted successfully.")
    except ProtectedError:
        messages.error(request, "This course cannot be deleted while students are enrolled in it.")
    return redirect("add_course")


@role_required("1")
def add_staff(request):
    return render(request, "academics/add_staff.html", {"staffs": Staff.objects.select_related("admin")})


@role_required("1")
@require_POST
def add_staff_save(request):
    data = {
        "first_name": request.POST.get("first_name", "").strip(),
        "last_name": request.POST.get("last_name", "").strip(),
        "username": request.POST.get("username", "").strip(),
        "email": request.POST.get("email", "").strip(),
        "password": request.POST.get("password", ""),
        "address": request.POST.get("address", "").strip(),
    }
    if not all(data.values()):
        messages.error(request, "All staff fields are required.")
        return redirect("add_staff")

    try:
        with transaction.atomic():
            user = CustomUser.objects.create_user(
                username=data["username"],
                email=data["email"],
                password=data["password"],
                first_name=data["first_name"],
                last_name=data["last_name"],
                user_type="2",
            )
            user.staff.address = data["address"]
            user.staff.save(update_fields=["address"])
        messages.success(request, "Staff account created successfully.")
    except IntegrityError:
        messages.error(request, "That username may already be in use.")
    except Exception:
        messages.error(request, "Unable to create the staff account. Check the submitted details.")
    return redirect("add_staff")


@role_required("1")
@require_POST
def delete_staff(request, staff_id):
    staff = get_object_or_404(Staff, pk=staff_id)
    staff.admin.delete()
    messages.success(request, "Staff account deleted.")
    return redirect("add_staff")


@role_required("1")
def add_student(request):
    context = {
        "courses": Course.objects.all(),
        "sessions": SessionYear.objects.all(),
        "students": Student.objects.select_related("admin", "course", "session_year"),
    }
    return render(request, "academics/add_student.html", context)


@role_required("1")
@require_POST
def add_student_save(request):
    fields = {
        "first_name": request.POST.get("first_name", "").strip(),
        "last_name": request.POST.get("last_name", "").strip(),
        "username": request.POST.get("username", "").strip(),
        "email": request.POST.get("email", "").strip(),
        "password": request.POST.get("password", ""),
        "address": request.POST.get("address", "").strip(),
        "gender": request.POST.get("gender", ""),
    }
    course = _posted_object(Course, request.POST.get("course"))
    session = _posted_object(SessionYear, request.POST.get("session"))
    if not all(fields.values()) or course is None or session is None:
        messages.error(request, "Complete all required student fields and select a valid course and session.")
        return redirect("add_student")
    if fields["gender"] not in dict(Student.GENDER_CHOICES):
        messages.error(request, "Select a valid gender option.")
        return redirect("add_student")

    try:
        with transaction.atomic():
            user = CustomUser.objects.create_user(
                username=fields["username"],
                email=fields["email"],
                password=fields["password"],
                first_name=fields["first_name"],
                last_name=fields["last_name"],
                user_type="3",
            )
            Student.objects.create(
                admin=user,
                address=fields["address"],
                gender=fields["gender"],
                course=course,
                session_year=session,
                profile_pic=request.FILES.get("profile_pic"),
            )
        messages.success(request, "Student account created successfully.")
    except IntegrityError:
        messages.error(request, "That username may already be in use.")
    except Exception:
        messages.error(request, "Unable to create the student account. Check the submitted details.")
    return redirect("add_student")


@role_required("1")
@require_POST
def delete_student(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    student.admin.delete()
    messages.success(request, "Student account deleted.")
    return redirect("add_student")


@role_required("1")
def add_subject(request):
    context = {
        "courses": Course.objects.all(),
        "staffs": CustomUser.objects.filter(user_type="2", is_active=True),
        "subjects": Subject.objects.select_related("course", "staff"),
    }
    return render(request, "academics/add_subject.html", context)


@role_required("1")
@require_POST
def add_subject_save(request):
    name = request.POST.get("subject_name", "").strip()
    course = _posted_object(Course, request.POST.get("course"))
    staff = _posted_object(CustomUser, request.POST.get("staff"), user_type="2", is_active=True)
    if not name or course is None or staff is None:
        messages.error(request, "Provide a subject name and select a valid course and staff member.")
        return redirect("add_subject")
    try:
        Subject.objects.create(name=name, course=course, staff=staff)
        messages.success(request, "Subject added successfully.")
    except IntegrityError:
        messages.error(request, "That subject already exists for the selected course.")
    return redirect("add_subject")


@role_required("1")
@require_POST
def delete_subject(request, subject_id):
    get_object_or_404(Subject, pk=subject_id).delete()
    messages.success(request, "Subject deleted successfully.")
    return redirect("add_subject")


@role_required("2")
def take_attendance(request):
    context = {
        "subjects": Subject.objects.filter(staff=request.user).select_related("course"),
        "sessions": SessionYear.objects.all(),
    }
    return render(request, "academics/take_attendance.html", context)


@role_required("2")
@require_POST
def get_students(request):
    subject = _posted_object(Subject, request.POST.get("subject"), staff=request.user)
    session = _posted_object(SessionYear, request.POST.get("session"))
    if subject is None or session is None:
        return JsonResponse({"error": "Select a valid subject and academic session."}, status=400)
    students = Student.objects.filter(
        course=subject.course,
        session_year=session,
    ).select_related("admin").order_by("admin__last_name", "admin__first_name")
    return JsonResponse({
        "students": [
            {
                "id": student.pk,
                "name": student.admin.get_full_name() or student.admin.username,
            }
            for student in students
        ]
    })


@role_required("2")
@require_POST
def save_attendance_data(request):
    subject = _posted_object(Subject, request.POST.get("subject_id"), staff=request.user)
    session = _posted_object(SessionYear, request.POST.get("session_id"))
    if subject is None or session is None:
        return JsonResponse({"error": "The selected subject or academic session is invalid."}, status=400)
    attendance_date = parse_date(request.POST.get("attendance_date", ""))

    if attendance_date is None:
        return JsonResponse({"error": "A valid attendance date is required."}, status=400)
    if not session.session_start <= attendance_date <= session.session_end:
        return JsonResponse({"error": "The attendance date must fall within the selected academic session."}, status=400)

    try:
        submitted = json.loads(request.POST.get("student_ids", "[]"))
        if not isinstance(submitted, list) or not submitted:
            return JsonResponse({"error": "Select at least one student."}, status=400)

        student_status = {}
        for item in submitted:
            student_id = int(item["id"])
            status = item["status"]
            if status not in (0, 1, False, True):
                raise ValueError
            student_status[student_id] = bool(status)
        if len(student_status) != len(submitted):
            raise ValueError
    except (ValueError, TypeError, KeyError, json.JSONDecodeError):
        return JsonResponse({"error": "The attendance submission is invalid."}, status=400)

    students = Student.objects.filter(
        pk__in=student_status,
        course=subject.course,
        session_year=session,
    )
    if students.count() != len(student_status):
        return JsonResponse({"error": "One or more selected students do not belong to this subject's course and session."}, status=400)

    try:
        with transaction.atomic():
            attendance, created = Attendance.objects.get_or_create(
                subject=subject,
                session_year=session,
                attendance_date=attendance_date,
            )
            if not created:
                return JsonResponse({"error": "Attendance has already been recorded for this subject, session, and date."}, status=409)

            AttendanceReport.objects.bulk_create([
                AttendanceReport(
                    attendance=attendance,
                    student=student,
                    status=student_status[student.pk],
                )
                for student in students
            ])
    except IntegrityError:
        return JsonResponse({"error": "Attendance could not be saved because a conflicting record exists."}, status=409)

    return JsonResponse({"message": "Attendance saved successfully."}, status=201)


@role_required("3")
def student_view_attendance(request):
    student = get_object_or_404(Student, admin=request.user)
    subjects = Subject.objects.filter(course=student.course)
    return render(request, "academics/student_view_attendance.html", {"subjects": subjects})


@role_required("3")
@require_POST
def student_view_attendance_post(request):
    student = get_object_or_404(Student, admin=request.user)
    subjects = Subject.objects.filter(course=student.course)
    subject = _posted_object(Subject, request.POST.get("subject"), course=student.course)
    if subject is None:
        messages.error(request, "Select a subject from your enrolled course.")
        return render(request, "academics/student_view_attendance.html", {"subjects": subjects})
    start_date = parse_date(request.POST.get("start_date", ""))
    end_date = parse_date(request.POST.get("end_date", ""))

    if start_date is None or end_date is None or start_date > end_date:
        messages.error(request, "Enter a valid date range. The start date must not be after the end date.")
        return render(request, "academics/student_view_attendance.html", {
            "subjects": subjects,
            "selected_subject": subject,
            "start_date": request.POST.get("start_date", ""),
            "end_date": request.POST.get("end_date", ""),
        })

    attendance_reports = AttendanceReport.objects.filter(
        student=student,
        attendance__subject=subject,
        attendance__session_year=student.session_year,
        attendance__attendance_date__range=(start_date, end_date),
    ).select_related("attendance", "attendance__subject").order_by("-attendance__attendance_date")

    return render(request, "academics/student_view_attendance.html", {
        "subjects": subjects,
        "attendance_reports": attendance_reports,
        "selected_subject": subject,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "searched": True,
    })

from django.shortcuts import render, redirect 
from django.http import HttpResponse          
from django.contrib import messages
from .models import CustomUser, Course, SessionYear, Staff, Subject, Student, Attendance, AttendanceReport
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from django.contrib.auth import authenticate, login, logout

def login_page(request):
    return render(request, "core/login.html")

def do_login(request):
    if request.method != "POST":
        return HttpResponse("<h2>Method Not Allowed</h2>")
    user_email = request.POST.get("email")
    user_pass = request.POST.get("password")

    user = authenticate(request, username=user_email, password=user_pass)

    if user is not None:
        login(request, user)
        user_type = user.user_type

        if user_type == '1':
            return redirect('admin_home')
        elif user_type == '2':
            return redirect('staff_home')
        elif user_type == '3':
            return redirect('student_home')
        else:
            return redirect('admin_home')
    else:
        messages.error(request, "Invalid Login Details")
        return redirect('login_page')

def user_logout(request):
    logout(request)
    return redirect('login_page')

def admin_home(request):
    student_count = Student.objects.all().count()
    staff_count = Staff.objects.all().count()
    course_count = Course.objects.all().count()
    subject_count = Subject.objects.all().count()

    context = {
        "student_count": student_count,
        "staff_count": staff_count,
        "course_count": course_count,
        "subject_count": subject_count
    }
    return render(request, "core/admin_home.html", context)

def staff_home(request):
    return render(request, "core/staff_home.html")

def student_home(request):
    return render(request, "core/student_home.html")

def add_course(request):
    courses = Course.objects.all()
    return render(request, "core/add_course.html", {"courses": courses})
def delete_course(request, course_id):
    try:
        course = Course.objects.get(id=course_id)
        course.delete()
        messages.success(request, "Course Deleted Successfully")
    except:
        messages.error(request, "Failed to Delete Course")
    return redirect('add_course')

def add_course_save(request):
    if request.method != "POST":
        return HttpResponse("Method Not Allowed")

def add_staff(request):
    staffs = Staff.objects.all()
    return render(request, "core/add_staff.html", {"staffs": staffs})
def delete_staff(request, staff_id):
    try:
        staff = Staff.objects.get(id=staff_id)
        staff.admin.delete()
        messages.success(request, "Staff Deleted Successfully")
    except:
        messages.error(request, "Failed to Delete Staff")
    return redirect('add_staff')

def add_student(request):
    courses = Course.objects.all()
    sessions = SessionYear.objects.all()
    students = Student.objects.all() 
    
    context = {
        "courses": courses, 
        "sessions": sessions,
        "students": students 
    }
    return render(request, "core/add_student.html", context)

def delete_student(request, student_id):
    try:
        student = Student.objects.get(id=student_id)
        student.admin.delete()
        messages.success(request, "Student Deleted Successfully")
    except:
        messages.error(request, "Failed to Delete Student")
        
    return redirect('add_student')


def add_subject(request):
    courses = Course.objects.all()
    staffs = CustomUser.objects.filter(user_type=2)
    subjects = Subject.objects.all()
    context = {
        "courses": courses,
        "staffs": staffs,
        "subjects": subjects
    }
    return render(request, "core/add_subject.html", context)
def delete_subject(request, subject_id):
    try:
        subject = Subject.objects.get(id=subject_id)
        subject.delete()
        messages.success(request, "Subject Deleted Successfully")
    except:
        messages.error(request, "Failed to Delete Subject")
    return redirect('add_subject')



def staff_home(request):
    staff_obj = Staff.objects.get(admin=request.user)
    
    subjects = Subject.objects.filter(staff=request.user)
    
    course_id_list = subjects.values_list('course_id', flat=True)
    students_count = Student.objects.filter(course__in=course_id_list).count()
    
    attendance_count = Attendance.objects.filter(subject__in=subjects).count()
    
    context = {
        "students_count": students_count,
        "attendance_count": attendance_count,
        "subjects": subjects
    }
    return render(request, "core/staff_home.html", context)


def add_staff_save(request):
    if request.method != "POST":
        return HttpResponse("Method Not Allowed")
    
    first_name = request.POST.get("first_name")
    last_name = request.POST.get("last_name")
    username = request.POST.get("username")
    email = request.POST.get("email")
    password = request.POST.get("password")
    address = request.POST.get("address")

    try:
        user = CustomUser.objects.create_user(username=username, password=password, email=email, first_name=first_name, last_name=last_name, user_type=2)
        user.staff.address = address
        user.staff.save()
        messages.success(request, "Successfully Added Staff")
        return redirect('add_staff')
    except Exception as e:
        messages.error(request, "Failed to Add Staff: " + str(e))
        return redirect('add_staff')

def add_subject_save(request):
    if request.method != "POST":
        return HttpResponse("Method Not Allowed")

    subject_name = request.POST.get("subject_name")
    course_id = request.POST.get("course")
    staff_id = request.POST.get("staff")

    try:
        course_obj = Course.objects.get(id=course_id)
        staff_obj = CustomUser.objects.get(id=staff_id)

        subject = Subject(name=subject_name, course=course_obj, staff=staff_obj)
        subject.save()
        messages.success(request, "Successfully Added Subject")
        return redirect('add_subject')
    except Exception as e:
        messages.error(request, "Failed to Add Subject: " + str(e))
        return redirect('add_subject')

def add_student(request):
    courses = Course.objects.all()
    sessions = SessionYear.objects.all()
    
    context = {
        "courses": courses,
        "sessions": sessions
    }
    
    return render(request, "core/add_student.html", context)

def add_student_save(request):
    if request.method != "POST":
        return HttpResponse("Method Not Allowed")

    first_name = request.POST.get("first_name")
    last_name = request.POST.get("last_name")
    username = request.POST.get("username")
    email = request.POST.get("email")
    password = request.POST.get("password")
    address = request.POST.get("address")
    gender = request.POST.get("gender")
    
    course_id = request.POST.get("course")
    session_id = request.POST.get("session")
    
    profile_pic = request.FILES.get("profile_pic")

    try:
        course_obj = Course.objects.get(id=course_id)
        session_obj = SessionYear.objects.get(id=session_id)

        user = CustomUser.objects.create_user(username=username, password=password, email=email, first_name=first_name, last_name=last_name, user_type=3)

        user.student = Student.objects.create(
            admin=user, 
            course=course_obj, 
            session_year=session_obj, 
            address=address, 
            gender=gender, 
            profile_pic=profile_pic
        )
        user.save()

        messages.success(request, "Successfully Added Student")
        return redirect('add_student')
    except Exception as e:
        messages.error(request, "Failed to Add Student: " + str(e))
        return redirect('add_student')

def add_course_save(request):
    if request.method != "POST":
        return HttpResponse("Method Not Allowed")
    
    course_name = request.POST.get("course")
    
    try:
        course_model = Course(name=course_name)
        course_model.save()
        messages.success(request, "Successfully Added Course")
        return redirect('add_course') 
    except:
        messages.error(request, "Failed to Add Course")
        return redirect('add_course') 

def take_attendance(request):
    subjects = Subject.objects.filter(staff=request.user)
    sessions = SessionYear.objects.all()
    context = {
        "subjects": subjects,
        "sessions": sessions
    }
    return render(request, "core/take_attendance.html", context)

def student_view_attendance(request):
    try:
        student = Student.objects.get(admin=request.user)
    except Student.DoesNotExist:
        return HttpResponse("Access Denied: You are not a Student.")
        
    subjects = Subject.objects.filter(course=student.course)
    context = {"subjects": subjects}
    return render(request, "core/student_view_attendance.html", context)

def student_view_attendance_post(request):
    subject_id = request.POST.get("subject")
    start_date = request.POST.get("start_date")
    end_date = request.POST.get("end_date")

    subject_obj = Subject.objects.get(id=subject_id)
    student_obj = Student.objects.get(admin=request.user)

    attendance_data = AttendanceReport.objects.filter(
        attendance__subject=subject_obj,
        student=student_obj
    )

    return render(request, "core/student_view_attendance.html", {
        "subjects": Subject.objects.filter(course=student_obj.course),
        "attendance_reports": attendance_data,
        "selected_subject": subject_obj
    })

@csrf_exempt
def get_students(request):
    subject_id = request.POST.get("subject")
    session_id = request.POST.get("session")

    try:
        subject = Subject.objects.get(id=subject_id)
        students = Student.objects.filter(course=subject.course, session_year_id=session_id)
        
        student_data = []
        for student in students:
            data = {
                "id": student.id, 
                "name": student.admin.first_name + " " + student.admin.last_name
            }
            student_data.append(data)
            
        return JsonResponse(json.dumps(student_data), safe=False)
    except Exception as e:
        return JsonResponse([], safe=False)

@csrf_exempt
def save_attendance_data(request):
    student_ids = request.POST.get("student_ids")
    subject_id = request.POST.get("subject_id")
    attendance_date = request.POST.get("attendance_date")
    session_id = request.POST.get("session_id")

    subject_model = Subject.objects.get(id=subject_id)
    session_model = SessionYear.objects.get(id=session_id)

    attendance = Attendance(subject=subject_model, attendance_date=attendance_date, session_year=session_model)
    attendance.save()

    student_json = json.loads(student_ids)
    
    for stud in student_json:
        student = Student.objects.get(id=stud['id'])
        attendance_report = AttendanceReport(student=student, attendance=attendance, status=stud['status'])
        attendance_report.save()

    return HttpResponse("OK")
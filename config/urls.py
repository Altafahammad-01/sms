from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path

from academics import views


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.login_page, name="login_page"),
    path("do_login/", views.do_login, name="do_login"),
    path("logout/", views.user_logout, name="logout"),

    path("admin_home/", views.admin_home, name="admin_home"),
    path("add_course/", views.add_course, name="add_course"),
    path("add_course_save/", views.add_course_save, name="add_course_save"),
    path("delete_course/<int:course_id>/", views.delete_course, name="delete_course"),
    path("add_staff/", views.add_staff, name="add_staff"),
    path("add_staff_save/", views.add_staff_save, name="add_staff_save"),
    path("delete_staff/<int:staff_id>/", views.delete_staff, name="delete_staff"),
    path("add_student/", views.add_student, name="add_student"),
    path("add_student_save/", views.add_student_save, name="add_student_save"),
    path("delete_student/<int:student_id>/", views.delete_student, name="delete_student"),
    path("add_subject/", views.add_subject, name="add_subject"),
    path("add_subject_save/", views.add_subject_save, name="add_subject_save"),
    path("delete_subject/<int:subject_id>/", views.delete_subject, name="delete_subject"),

    path("staff_home/", views.staff_home, name="staff_home"),
    path("take_attendance/", views.take_attendance, name="take_attendance"),
    path("get_students/", views.get_students, name="get_students"),
    path("save_attendance_data/", views.save_attendance_data, name="save_attendance_data"),

    path("student_home/", views.student_home, name="student_home"),
    path("student_view_attendance/", views.student_view_attendance, name="student_view_attendance"),
    path("student_view_attendance_post/", views.student_view_attendance_post, name="student_view_attendance_post"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

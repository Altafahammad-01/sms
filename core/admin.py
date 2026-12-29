from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Course, Subject, Student, Staff, SessionYear, Attendance, AttendanceReport

class UserModel(UserAdmin):
    pass

admin.site.register(CustomUser, UserModel)
admin.site.register(Course)
admin.site.register(Subject)
admin.site.register(Student)
admin.site.register(Staff)
admin.site.register(SessionYear)
admin.site.register(Attendance)
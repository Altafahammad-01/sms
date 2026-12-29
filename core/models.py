from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


class CustomUser(AbstractUser):
    USER_TYPE_CHOICES = (
        ("1", "HOD"),
        ("2", "Staff"),
        ("3", "Student"),
    )
    user_type = models.CharField(
        max_length=1,
        choices=USER_TYPE_CHOICES,
        default="1",
    )

    def __str__(self):
        return self.username


class SessionYear(models.Model):
    session_start = models.DateField()
    session_end = models.DateField()

    class Meta:
        ordering = ("-session_start",)

    def clean(self):
        super().clean()
        if self.session_start and self.session_end and self.session_start > self.session_end:
            raise ValidationError({"session_end": "Session end date must be on or after the start date."})

    def __str__(self):
        return f"{self.session_start} to {self.session_end}"


class Course(models.Model):
    name = models.CharField(max_length=120)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("name",)
        constraints = [models.UniqueConstraint(fields=("name",), name="unique_course_name")]

    def __str__(self):
        return self.name


class Subject(models.Model):
    name = models.CharField(max_length=120)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="subjects")
    staff = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        limit_choices_to={"user_type": "2"},
        related_name="assigned_subjects",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("course__name", "name")
        constraints = [
            models.UniqueConstraint(fields=("name", "course"), name="unique_subject_per_course"),
        ]

    def __str__(self):
        return f"{self.name} ({self.course.name})"


class Staff(models.Model):
    admin = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name="staff")
    address = models.TextField(blank=True)
    profile_pic = models.ImageField(upload_to="profile_pic/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.admin.get_full_name() or self.admin.username


class Student(models.Model):
    GENDER_CHOICES = (
        ("M", "Male"),
        ("F", "Female"),
        ("O", "Other"),
    )

    admin = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name="student")
    address = models.TextField()
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    profile_pic = models.ImageField(upload_to="profile_pic/", blank=True, null=True)
    session_year = models.ForeignKey(SessionYear, on_delete=models.PROTECT, related_name="students")
    course = models.ForeignKey(Course, on_delete=models.PROTECT, related_name="students")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("admin__last_name", "admin__first_name", "admin__username")

    def __str__(self):
        return self.admin.get_full_name() or self.admin.username


class Attendance(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="attendance_sessions")
    attendance_date = models.DateField()
    session_year = models.ForeignKey(SessionYear, on_delete=models.PROTECT, related_name="attendance_sessions")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-attendance_date",)
        constraints = [
            models.UniqueConstraint(
                fields=("subject", "session_year", "attendance_date"),
                name="unique_attendance_session",
            ),
        ]

    def __str__(self):
        return f"{self.subject} - {self.attendance_date}"


class AttendanceReport(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="attendance_reports")
    attendance = models.ForeignKey(Attendance, on_delete=models.CASCADE, related_name="reports")
    status = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("student", "attendance"),
                name="unique_student_attendance_report",
            ),
        ]

    def __str__(self):
        status = "Present" if self.status else "Absent"
        return f"{self.student} - {status}"


@receiver(post_save, sender=CustomUser)
def create_staff_profile(sender, instance, created, **kwargs):
    if created and instance.user_type == "2":
        Staff.objects.get_or_create(admin=instance, defaults={"address": ""})

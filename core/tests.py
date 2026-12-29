import json
from datetime import date

from django.test import TestCase
from django.urls import reverse

from .models import (
    Attendance,
    AttendanceReport,
    Course,
    CustomUser,
    SessionYear,
    Student,
    Subject,
)


class CollegeManagementWorkflowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.hod = CustomUser.objects.create_user(
            username="hod",
            password="test-password-123",
            user_type="1",
        )
        cls.staff_user = CustomUser.objects.create_user(
            username="staff",
            password="test-password-123",
            user_type="2",
            first_name="Teaching",
            last_name="Staff",
        )
        cls.student_user = CustomUser.objects.create_user(
            username="student",
            password="test-password-123",
            user_type="3",
            first_name="Test",
            last_name="Student",
        )
        cls.course = Course.objects.create(name="Computer Science")
        cls.session = SessionYear.objects.create(
            session_start=date(2026, 6, 1),
            session_end=date(2027, 5, 31),
        )
        cls.student = Student.objects.create(
            admin=cls.student_user,
            address="Test address",
            gender="M",
            course=cls.course,
            session_year=cls.session,
        )
        cls.subject = Subject.objects.create(
            name="Database Management",
            course=cls.course,
            staff=cls.staff_user,
        )

    def test_role_restrictions_block_wrong_account_type(self):
        self.client.force_login(self.student_user)
        response = self.client.get(reverse("admin_home"))
        self.assertEqual(response.status_code, 403)

    def test_student_dashboard_calculates_attendance_statistics(self):
        attendance = Attendance.objects.create(
            subject=self.subject,
            attendance_date=date(2026, 7, 10),
            session_year=self.session,
        )
        AttendanceReport.objects.create(
            student=self.student,
            attendance=attendance,
            status=True,
        )

        self.client.force_login(self.student_user)
        response = self.client.get(reverse("student_home"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_attendance"], 1)
        self.assertEqual(response.context["present_attendance"], 1)
        self.assertEqual(response.context["absent_attendance"], 0)
        self.assertEqual(response.context["subjects"].count(), 1)

    def test_student_attendance_history_respects_date_range(self):
        inside = Attendance.objects.create(
            subject=self.subject,
            attendance_date=date(2026, 7, 10),
            session_year=self.session,
        )
        outside = Attendance.objects.create(
            subject=self.subject,
            attendance_date=date(2026, 8, 10),
            session_year=self.session,
        )
        AttendanceReport.objects.create(student=self.student, attendance=inside, status=True)
        AttendanceReport.objects.create(student=self.student, attendance=outside, status=False)

        self.client.force_login(self.student_user)
        response = self.client.post(
            reverse("student_view_attendance_post"),
            {
                "subject": self.subject.pk,
                "start_date": "2026-07-01",
                "end_date": "2026-07-31",
            },
        )

        self.assertEqual(response.status_code, 200)
        reports = response.context["attendance_reports"]
        self.assertEqual(reports.count(), 1)
        self.assertEqual(reports.first().attendance, inside)

    def test_staff_can_fetch_only_students_for_assigned_subject(self):
        self.client.force_login(self.staff_user)
        response = self.client.post(
            reverse("get_students"),
            {"subject": self.subject.pk, "session": self.session.pk},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["students"][0]["id"], self.student.pk)

    def test_staff_can_save_attendance_once(self):
        self.client.force_login(self.staff_user)
        payload = {
            "subject_id": self.subject.pk,
            "session_id": self.session.pk,
            "attendance_date": "2026-07-15",
            "student_ids": json.dumps([{"id": self.student.pk, "status": 1}]),
        }

        response = self.client.post(reverse("save_attendance_data"), payload)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Attendance.objects.count(), 1)
        self.assertEqual(AttendanceReport.objects.get().status, True)

        duplicate = self.client.post(reverse("save_attendance_data"), payload)
        self.assertEqual(duplicate.status_code, 409)
        self.assertEqual(Attendance.objects.count(), 1)

    def test_staff_cannot_submit_student_from_another_course_or_session(self):
        other_course = Course.objects.create(name="Electronics")
        other_student_user = CustomUser.objects.create_user(
            username="otherstudent",
            password="test-password-123",
            user_type="3",
        )
        other_student = Student.objects.create(
            admin=other_student_user,
            address="Other address",
            gender="F",
            course=other_course,
            session_year=self.session,
        )

        self.client.force_login(self.staff_user)
        response = self.client.post(
            reverse("save_attendance_data"),
            {
                "subject_id": self.subject.pk,
                "session_id": self.session.pk,
                "attendance_date": "2026-07-15",
                "student_ids": json.dumps([{"id": other_student.pk, "status": 1}]),
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Attendance.objects.count(), 0)

    def test_course_deletion_requires_post(self):
        self.client.force_login(self.hod)
        response = self.client.get(reverse("delete_course", args=[self.course.pk]))
        self.assertEqual(response.status_code, 405)
        self.assertTrue(Course.objects.filter(pk=self.course.pk).exists())
    def test_staff_cannot_record_attendance_outside_academic_session(self):
        self.client.force_login(self.staff_user)
        response = self.client.post(
            reverse("save_attendance_data"),
            {
                "subject_id": self.subject.pk,
                "session_id": self.session.pk,
                "attendance_date": "2027-06-01",
                "student_ids": json.dumps([{"id": self.student.pk, "status": 1}]),
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Attendance.objects.count(), 0)


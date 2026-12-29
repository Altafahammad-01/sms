from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="customuser",
            name="user_type",
            field=models.CharField(
                choices=[("1", "HOD"), ("2", "Staff"), ("3", "Student")],
                default="1",
                max_length=1,
            ),
        ),
        migrations.AlterField(
            model_name="subject",
            name="staff",
            field=models.ForeignKey(
                limit_choices_to={"user_type": "2"},
                on_delete=django.db.models.deletion.CASCADE,
                related_name="assigned_subjects",
                to="core.customuser",
            ),
        ),
        migrations.AlterField(
            model_name="staff",
            name="address",
            field=models.TextField(blank=True),
        ),
        migrations.AlterField(
            model_name="student",
            name="course",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="students",
                to="core.course",
            ),
        ),
        migrations.AlterField(
            model_name="student",
            name="session_year",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="students",
                to="core.sessionyear",
            ),
        ),
        migrations.AlterField(
            model_name="attendance",
            name="session_year",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="attendance_sessions",
                to="core.sessionyear",
            ),
        ),
        migrations.AddConstraint(
            model_name="course",
            constraint=models.UniqueConstraint(fields=("name",), name="unique_course_name"),
        ),
        migrations.AddConstraint(
            model_name="subject",
            constraint=models.UniqueConstraint(fields=("name", "course"), name="unique_subject_per_course"),
        ),
        migrations.AddConstraint(
            model_name="attendance",
            constraint=models.UniqueConstraint(
                fields=("subject", "session_year", "attendance_date"),
                name="unique_attendance_session",
            ),
        ),
        migrations.AddConstraint(
            model_name="attendancereport",
            constraint=models.UniqueConstraint(
                fields=("student", "attendance"),
                name="unique_student_attendance_report",
            ),
        ),
    ]

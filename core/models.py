from django.db import models
from django.contrib.auth.models import AbstractUser
from django.db.models.signals import post_save
from django.dispatch import receiver

class CustomUser(AbstractUser):
    USER_TYPE_CHOICES = (
        (1, 'HOD'),
        (2, 'Staff'),
        (3, 'Student'),
    )
    user_type = models.CharField(default=1, choices=USER_TYPE_CHOICES, max_length=10)

class SessionYear(models.Model):
    session_start = models.DateField()
    session_end = models.DateField()
    
    def __str__(self):
        return f"{self.session_start} to {self.session_end}"

class Course(models.Model):
    name = models.CharField(max_length=120)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Subject(models.Model):
    name = models.CharField(max_length=120)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    staff = models.ForeignKey(CustomUser, on_delete=models.CASCADE, limit_choices_to={'user_type': 2})
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name

class Student(models.Model):
    admin = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    address = models.TextField()
    gender_choices=[
        ('M', 'Male'),
        ('F','Female'),
        ('O', 'Others'),
    ]
    gender = models.CharField(
        max_length=1,
        choices=gender_choices
    )
    profile_pic = models.ImageField(upload_to='profile_pic/', blank=True, null=True)
    session_year = models.ForeignKey(SessionYear, on_delete=models.DO_NOTHING)
    course = models.ForeignKey(Course, on_delete=models.DO_NOTHING)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.admin.username

class Staff(models.Model):
    admin = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    address = models.TextField()
    profile_pic = models.ImageField(upload_to='profile_pic/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.admin.username

class Attendance(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    attendance_date = models.DateField()
    session_year = models.ForeignKey(SessionYear, on_delete=models.DO_NOTHING)
    created_at = models.DateTimeField(auto_now_add=True)

class AttendanceReport(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    attendance = models.ForeignKey(Attendance, on_delete=models.CASCADE)
    status = models.BooleanField(default=False) 
    created_at = models.DateTimeField(auto_now_add=True)

@receiver(post_save, sender=CustomUser)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        if instance.user_type == 1:  
            pass 
        elif instance.user_type == 2:  
            Staff.objects.create(admin=instance, address="")
        elif instance.user_type == 3:  
            pass

@receiver(post_save, sender=CustomUser)
def save_user_profile(sender, instance, **kwargs):
    if instance.user_type == 2:
        instance.staff.save()
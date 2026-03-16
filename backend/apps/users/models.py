from django.db import models
from django.contrib.auth.models import AbstractUser


class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('teacher', 'Teacher'),
        ('student', 'Student'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')

    def __str__(self):
        return f"{self.username} ({self.role})"


class ActivityLog(models.Model):
    ACTIVITY_CHOICES = [
        ('student_added', 'Student Added'),
        ('student_updated', 'Student Updated'),
        ('student_deleted', 'Student Deleted'),
        ('course_added', 'Course Added'),
        ('course_updated', 'Course Updated'),
        ('course_deleted', 'Course Deleted'),
        ('enrollment_added', 'Enrollment Added'),
        ('enrollment_updated', 'Enrollment Updated'),
        ('enrollment_deleted', 'Enrollment Deleted'),
        ('attendance_marked', 'Attendance Marked'),
        ('attendance_updated', 'Attendance Updated'),
        ('attendance_deleted', 'Attendance Deleted'),
    ]

    type = models.CharField(max_length=32, choices=ACTIVITY_CHOICES)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"[{self.timestamp}] {self.message}"

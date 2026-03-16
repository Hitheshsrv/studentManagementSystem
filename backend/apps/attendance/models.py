from django.db import models
from apps.students.models import Student
from apps.courses.models import Course


class Attendance(models.Model):
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
    ]

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendance_records')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='attendance_records')
    date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)

    class Meta:
        unique_together = ['student', 'course', 'date']
        ordering = ['-date', 'student__name']

    def __str__(self):
        return f"{self.student.name} - {self.course.title} - {self.date} ({self.status})"

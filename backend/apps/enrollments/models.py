from django.db import models
from apps.students.models import Student
from apps.courses.models import Course


class Enrollment(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('dropped', 'Dropped'),
        ('completed', 'Completed'),
    ]
    GRADE_CHOICES = [
        ('A', 'A'),
        ('B', 'B'),
        ('C', 'C'),
        ('D', 'D'),
        ('F', 'F'),
        ('', 'Not Graded'),
    ]

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    date_enrolled = models.DateField(auto_now_add=True)
    grade = models.CharField(max_length=1, choices=GRADE_CHOICES, blank=True, default='')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')

    class Meta:
        unique_together = ['student', 'course']
        ordering = ['-date_enrolled']

    def __str__(self):
        return f"{self.student.name} - {self.course.title}"

from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from apps.users.models import ActivityLog
from apps.students.models import Student
from apps.courses.models import Course
from apps.enrollments.models import Enrollment
from apps.attendance.models import Attendance


def _create_activity(activity_type, message):
    ActivityLog.objects.create(type=activity_type, message=message)


@receiver(post_save, sender=Student)
def log_student_save(sender, instance, created, **kwargs):
    if created:
        _create_activity('student_added', f"Added student {instance.name}")
    else:
        _create_activity('student_updated', f"Updated student {instance.name}")


@receiver(post_delete, sender=Student)
def log_student_delete(sender, instance, **kwargs):
    _create_activity('student_deleted', f"Deleted student {instance.name}")


@receiver(post_save, sender=Course)
def log_course_save(sender, instance, created, **kwargs):
    if created:
        _create_activity('course_added', f"Added course {instance.code} - {instance.title}")
    else:
        _create_activity('course_updated', f"Updated course {instance.code} - {instance.title}")


@receiver(post_delete, sender=Course)
def log_course_delete(sender, instance, **kwargs):
    _create_activity('course_deleted', f"Deleted course {instance.code} - {instance.title}")


@receiver(post_save, sender=Enrollment)
def log_enrollment_save(sender, instance, created, **kwargs):
    if created:
        _create_activity('enrollment_added', f"Enrolled {instance.student.name} in {instance.course.title}")
    else:
        _create_activity('enrollment_updated', f"Updated enrollment for {instance.student.name} in {instance.course.title}")


@receiver(post_delete, sender=Enrollment)
def log_enrollment_delete(sender, instance, **kwargs):
    _create_activity('enrollment_deleted', f"Deleted enrollment for {instance.student.name} in {instance.course.title}")


@receiver(post_save, sender=Attendance)
def log_attendance_save(sender, instance, created, **kwargs):
    if created:
        _create_activity('attendance_marked', f"Marked attendance for {instance.student.name} in {instance.course.title} as {instance.status}")
    else:
        _create_activity('attendance_updated', f"Updated attendance for {instance.student.name} in {instance.course.title} to {instance.status}")


@receiver(post_delete, sender=Attendance)
def log_attendance_delete(sender, instance, **kwargs):
    _create_activity('attendance_deleted', f"Deleted attendance record for {instance.student.name} in {instance.course.title}")

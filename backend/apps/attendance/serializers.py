from rest_framework import serializers
from .models import Attendance
from apps.students.models import Student
from apps.courses.models import Course


class AttendanceSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.name', read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True)

    class Meta:
        model = Attendance
        fields = [
            'id', 'student', 'course', 'date', 'status',
            'student_name', 'course_title'
        ]

    def validate(self, attrs):
        student = attrs.get('student')
        course = attrs.get('course')
        date = attrs.get('date')
        if Attendance.objects.filter(student=student, course=course, date=date).exists():
            raise serializers.ValidationError("Attendance for this student, course, and date already exists.")
        return attrs


class BulkAttendanceSerializer(serializers.Serializer):
    course = serializers.PrimaryKeyRelatedField(queryset=Course.objects.all())
    date = serializers.DateField()
    attendance_data = serializers.ListField(
        child=serializers.DictField(
            child=serializers.CharField()
        )
    )

    def validate_attendance_data(self, value):
        for item in value:
            if 'student' not in item or 'status' not in item:
                raise serializers.ValidationError("Each attendance item must have 'student' and 'status'.")
            if item['status'] not in ['present', 'absent', 'late']:
                raise serializers.ValidationError("Status must be 'present', 'absent', or 'late'.")
        return value
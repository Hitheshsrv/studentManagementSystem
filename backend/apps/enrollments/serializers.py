from rest_framework import serializers
from .models import Enrollment
from apps.students.models import Student
from apps.courses.models import Course


class EnrollmentSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.name', read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True)
    course_code = serializers.CharField(source='course.code', read_only=True)

    class Meta:
        model = Enrollment
        fields = [
            'id', 'student', 'course', 'date_enrolled', 'grade', 'status',
            'student_name', 'course_title', 'course_code'
        ]
        read_only_fields = ['date_enrolled']

    def validate(self, attrs):
        student = attrs.get('student')
        course = attrs.get('course')
        if Enrollment.objects.filter(student=student, course=course).exists():
            raise serializers.ValidationError("This student is already enrolled in this course.")
        return attrs
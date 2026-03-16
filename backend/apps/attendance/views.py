from django.shortcuts import render
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import Attendance
from .serializers import AttendanceSerializer, BulkAttendanceSerializer
from apps.users.permissions import IsTeacherOrAdmin
from apps.enrollments.models import Enrollment


class AttendanceViewSet(viewsets.ModelViewSet):
    queryset = Attendance.objects.select_related('student', 'course')
    serializer_class = AttendanceSerializer
    permission_classes = [IsTeacherOrAdmin]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['student', 'course', 'date', 'status']
    search_fields = ['student__name', 'course__title']
    ordering_fields = ['date', 'status']
    ordering = ['-date']

    @action(detail=False, methods=['post'], url_path='bulk-mark')
    def bulk_mark_attendance(self, request):
        serializer = BulkAttendanceSerializer(data=request.data)
        if serializer.is_valid():
            course = serializer.validated_data['course']
            date = serializer.validated_data['date']
            attendance_data = serializer.validated_data['attendance_data']

            created_records = []
            for item in attendance_data:
                student_id = item['student']
                status_value = item['status']

                # Check if student is enrolled in the course
                if not Enrollment.objects.filter(student_id=student_id, course=course, status='active').exists():
                    continue  # Skip if not enrolled

                attendance, created = Attendance.objects.get_or_create(
                    student_id=student_id,
                    course=course,
                    date=date,
                    defaults={'status': status_value}
                )
                if not created:
                    attendance.status = status_value
                    attendance.save()

                created_records.append(attendance)

            return Response({
                'message': f'Attendance marked for {len(created_records)} students',
                'records': AttendanceSerializer(created_records, many=True).data
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

from rest_framework import status, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate, get_user_model
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .serializers import UserSerializer, UserUpdateSerializer, LoginSerializer
from .permissions import IsAdmin
from apps.students.models import Student
from apps.courses.models import Course
from apps.enrollments.models import Enrollment
from apps.attendance.models import Attendance
from .models import ActivityLog

User = get_user_model()


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    permission_classes = [IsAdmin]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['role']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    ordering_fields = ['username', 'date_joined']
    ordering = ['username']

    def get_serializer_class(self):
        if self.action in ['update', 'partial_update']:
            return UserUpdateSerializer
        return UserSerializer


@api_view(['GET'])
def dashboard_view(request):
    total_students = Student.objects.count()
    total_courses = Course.objects.count()
    total_enrollments = Enrollment.objects.count()
    attendance_rate = 0
    if total_enrollments > 0:
        present_count = Attendance.objects.filter(status='present').count()
        total_attendance_records = Attendance.objects.count()
        if total_attendance_records > 0:
            attendance_rate = (present_count / total_attendance_records) * 100

    # Build recent activities from ActivityLog
    recent_activities = []
    for activity in ActivityLog.objects.order_by('-timestamp')[:10]:
        icon = 'plus'
        if activity.type in ['student_added', 'student_updated', 'student_deleted']:
            icon = 'user-plus'
        elif activity.type in ['course_added', 'course_updated', 'course_deleted']:
            icon = 'book-open'
        elif activity.type in ['enrollment_added', 'enrollment_updated', 'enrollment_deleted']:
            icon = 'user-check'
        elif activity.type in ['attendance_marked', 'attendance_updated', 'attendance_deleted']:
            icon = 'calendar'

        recent_activities.append({
            'type': activity.type,
            'icon': icon,
            'message': activity.message,
            'timestamp': activity.timestamp.isoformat(),
        })

    return Response({
        'total_students': total_students,
        'total_courses': total_courses,
        'total_enrollments': total_enrollments,
        'attendance_rate': round(attendance_rate, 2),
        'recent_activities': recent_activities,
    })


@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        user = authenticate(
            username=serializer.validated_data['username'],
            password=serializer.validated_data['password']
        )
        if user:
            refresh = RefreshToken.for_user(user)
            return Response({
                'user': UserSerializer(user).data,
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                }
            })
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def logout_view(request):
    try:
        refresh_token = request.data.get('refresh')
        token = RefreshToken(refresh_token)
        token.blacklist()
        return Response({'message': 'Successfully logged out'}, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({'error': 'Invalid token'}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def refresh_token_view(request):
    try:
        refresh_token = request.data.get('refresh')
        token = RefreshToken(refresh_token)
        return Response({
            'access': str(token.access_token),
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({'error': 'Invalid token'}, status=status.HTTP_400_BAD_REQUEST)

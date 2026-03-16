from django.shortcuts import render
from rest_framework import viewsets, status
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.contrib.auth import get_user_model
from .models import Student
from .serializers import StudentSerializer
from apps.users.permissions import IsAdminOrReadOnly

User = get_user_model()


class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.select_related('user')
    serializer_class = StudentSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['gender', 'enrollment_date']
    search_fields = ['name', 'email', 'phone']
    ordering_fields = ['name', 'enrollment_date', 'date_of_birth']
    ordering = ['name']

    def create(self, request, *args, **kwargs):
        data = request.data.copy()

        # Create user first
        user_data = {
            'username': f"student_{data.get('email').replace('@', '_').replace('.', '_')}",  # Create unique username from email
            'email': data.get('email'),
            'first_name': data.get('name').split()[0] if data.get('name') else '',
            'last_name': ' '.join(data.get('name').split()[1:]) if data.get('name') and len(data.get('name').split()) > 1 else '',
            'password': 'student123',  # Default password
            'role': 'student'
        }

        try:
            user = User.objects.create_user(**user_data)
            # Create student with the user
            student_data = data.copy()
            student_data['user'] = user.id
            serializer = self.get_serializer(data=student_data)
            serializer.is_valid(raise_exception=True)
            self.perform_create(serializer)
            headers = self.get_success_headers(serializer.data)
            return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)
        except Exception as e:
            # If student creation fails, delete the user
            if 'user' in locals():
                user.delete()
            return Response({'error': f'Failed to create student: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)

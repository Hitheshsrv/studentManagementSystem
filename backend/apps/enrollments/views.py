from django.shortcuts import render
from rest_framework import viewsets
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import Enrollment
from .serializers import EnrollmentSerializer
from apps.users.permissions import IsAdminOrReadOnly


class EnrollmentViewSet(viewsets.ModelViewSet):
    queryset = Enrollment.objects.select_related('student', 'course')
    serializer_class = EnrollmentSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['student', 'course', 'status', 'grade']
    search_fields = ['student__name', 'course__title', 'course__code']
    ordering_fields = ['date_enrolled', 'status', 'grade']
    ordering = ['-date_enrolled']

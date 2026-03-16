from django.shortcuts import render
from rest_framework import viewsets
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import Course
from .serializers import CourseSerializer
from apps.users.permissions import IsAdminOrReadOnly


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['credits']
    search_fields = ['title', 'code', 'instructor_name']
    ordering_fields = ['title', 'code', 'credits']
    ordering = ['code']

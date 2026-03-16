from rest_framework import serializers
from .models import Course


class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ['id', 'title', 'code', 'description', 'credits', 'instructor_name']

    def create(self, validated_data):
        # Ensure code uniqueness
        code = validated_data.get('code')
        if Course.objects.filter(code=code).exists():
            raise serializers.ValidationError({"code": "A course with this code already exists."})
        return super().create(validated_data)
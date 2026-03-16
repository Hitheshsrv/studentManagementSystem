from rest_framework import serializers
from .models import Student


class StudentSerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source='user.username', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)

    class Meta:
        model = Student
        fields = [
            'id', 'user', 'name', 'email', 'date_of_birth', 'gender',
            'phone', 'address', 'enrollment_date', 'profile_photo',
            'user_username', 'user_email'
        ]
        read_only_fields = ['enrollment_date', 'user_username', 'user_email']

    def create(self, validated_data):
        # Ensure email uniqueness across students
        email = validated_data.get('email')
        if Student.objects.filter(email=email).exists():
            raise serializers.ValidationError({"email": "A student with this email already exists."})
        return super().create(validated_data)
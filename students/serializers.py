from django.conf import settings
from rest_framework import serializers

class CourseSerializer(serializers.ModelSerializer):
    # ... существующий код ...

    def validate_students(self, value):
        if len(value) > settings.MAX_STUDENTS_PER_COURSE:
            raise serializers.ValidationError(f"Максимум {settings.MAX_STUDENTS_PER_COURSE} студентов на курсе")
        return value
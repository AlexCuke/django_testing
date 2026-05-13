from rest_framework import serializers
from django.conf import settings
from students.models import Course


class CourseSerializer(serializers.ModelSerializer):

    class Meta:
        model = Course
        fields = ("id", "name", "students")

    # Это логика из дополнительного задания
    def validate_students(self, value):
        # settings.MAX_STUDENTS_PER_COURSE должен быть прописан в settings.py
        # Если вы еще не делали доп. задание, этот метод можно пока убрать
        max_students = getattr(settings, 'MAX_STUDENTS_PER_COURSE', 20)
        if len(value) > max_students:
            raise serializers.ValidationError(f"На курсе не может быть более {max_students} студентов.")
        return value
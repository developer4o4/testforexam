from rest_framework import serializers
from .models import Science, Department, Question, Option, Test

class OptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Option
        fields = ['uuid', 'text', 'is_true']

class QuestionSerializer(serializers.ModelSerializer):
    options = OptionSerializer(many=True, read_only=True)
    science_title = serializers.CharField(source='department.science.title', read_only=True)
    department_title = serializers.CharField(source='department.title', read_only=True)

    class Meta:
        model = Question
        fields = ['uuid', 'text', 'science_title', 'department_title', 'options']

class ScienceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Science
        fields = ['uuid', 'slug', 'title']

class DepartmentSerializer(serializers.ModelSerializer):
    science = ScienceSerializer(read_only=True)
    
    class Meta:
        model = Department
        fields = ['uuid', 'slug', 'title', 'science']

class TestListSerializer(serializers.ModelSerializer):
    """Testlar ro'yxatini ko'rish uchun (savollarsiz, yengilroq variant)"""
    class Meta:
        model = Test
        fields = ['slug', 'title', 'price', 'created_at']

class TestDetailSerializer(serializers.ModelSerializer):
    """Bitta testni barcha savollari bilan ko'rish uchun"""
    questions = QuestionSerializer(many=True, read_only=True)

    class Meta:
        model = Test
        fields = ['uuid', 'slug', 'title', 'price', 'questions']
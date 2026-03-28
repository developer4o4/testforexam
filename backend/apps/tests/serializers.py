from rest_framework import serializers
from .models import Science, Department, Question, Option, Test, Result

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
    is_available_now = serializers.SerializerMethodField()
    def get_is_available_now(self, obj):
        return obj.is_available_now()

    class Meta:
        model = Test
        fields = ['slug', 'title', 'price', 'created_at', 'duration', 'start_time', 'end_time', 'is_available_now']

class TestDetailSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)
    is_available_now = serializers.SerializerMethodField()

    def get_is_available_now(self, obj):
        return obj.is_available_now()

    class Meta:
        model = Test
        fields = ['uuid', 'slug', 'title', 'price', 'questions', 
                  'duration', 'created_at', 'start_time', 'end_time', 'is_available_now']
class SubmitAnswerSerializer(serializers.Serializer):
    user_test = serializers.IntegerField()
    question = serializers.IntegerField()
    option = serializers.IntegerField()


class ResultSerializer(serializers.ModelSerializer):
    test = serializers.CharField(source='user_test.test.title')

    class Meta:
        model = Result
        fields = ['id', 'test', 'total_questions', 'correct_answers', 'score', 'created_at']
from rest_framework import generics
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from .models import Test, Science, Department, UserTest, UserAnswer, Result
from .serializers import (
    TestListSerializer, 
    TestDetailSerializer, 
    ScienceSerializer, 
    DepartmentSerializer,
    ResultSerializer
)
from django.shortcuts import get_object_or_404
from apps.tests.models import Question, Option
import math
from django.utils import timezone
def calculate_rasch_results(test):
    user_tests = UserTest.objects.filter(test=test)
    questions = test.questions.all()

    question_stats = {}

    for question in questions:
        answers = UserAnswer.objects.filter(
            user_test__in=user_tests,
            question=question
        )

        total = answers.count()
        correct = sum(1 for a in answers if a.is_correct())

        if total == 0:
            difficulty = 0
        else:
            difficulty = math.log((total - correct + 0.5) / (correct + 0.5))

        question_stats[question.id] = difficulty

    for user_test in user_tests:
        answers = user_test.answers.all()

        score = 0
        correct_count = 0

        for a in answers:
            if a.is_correct():
                correct_count += 1
                score += question_stats.get(a.question.id, 0)

        Result.objects.update_or_create(
            user_test=user_test,
            defaults={
                "total_questions": test.questions.count(),
                "correct_answers": correct_count,
                "score": round(score, 2)
            }
        )

def auto_calculate_results():
    now = timezone.now()  # .time() olib tashlang
    tests = Test.objects.filter(
        end_time__lte=now,
        results_calculated=False
    )
    for test in tests:
        calculate_rasch_results(test)
        test.results_calculated = True
        test.save()
class ScienceListView(generics.ListAPIView):
    queryset = Science.objects.all()
    serializer_class = ScienceSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

class DepartmentListView(generics.ListAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        # Fan bo'yicha filter qilish imkoniyati: /api/departments/?science_slug=matematika
        queryset = Department.objects.all()
        science_slug = self.request.query_params.get('science_slug')
        if science_slug:
            queryset = queryset.filter(science__slug=science_slug)
        return queryset

class TestListView(generics.ListAPIView):
    queryset = Test.objects.all()
    serializer_class = TestListSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

class TestDetailView(generics.RetrieveAPIView):
    queryset = Test.objects.all()
    serializer_class = TestDetailSerializer
    lookup_field = 'slug' # ID o'rniga slug orqali qidirish uchun
    permission_classes = [IsAuthenticatedOrReadOnly]

from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
class StartTestView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, slug):
        test = get_object_or_404(Test, slug=slug)

        if not test.is_available_now():
            return Response({"error": "Test hozir mavjud emas"}, status=400)

        # Tugamagan UserTest bor bo'lsa uni qaytaramiz
        user_test = UserTest.objects.filter(
            user=request.user,
            test=test,
            finished_at__isnull=True
        ).first()

        if not user_test:
            user_test = UserTest.objects.create(
                user=request.user,
                test=test
            )

        serializer = TestDetailSerializer(test)

        return Response({
            "user_test_id": user_test.id,
            "test": serializer.data,
            "started_at": user_test.started_at
        })
class SubmitAnswerView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user_test_id = request.data.get("user_test")
        question_uuid = request.data.get("question")
        option_uuid = request.data.get("option")

        if not user_test_id or not question_uuid or not option_uuid:
            return Response({"error": "Barcha fieldlar majburiy"}, status=400)

        user_test = get_object_or_404(
            UserTest,
            id=user_test_id,
            user=request.user
        )

        if user_test.finished_at:
            return Response({"error": "Test tugagan"}, status=400)

        if user_test.is_time_over():
            user_test.finish()
            return Response({"error": "Vaqt tugadi"}, status=400)

        # 🔥 UUID orqali topamiz
        question = get_object_or_404(Question, uuid=question_uuid)
        option = get_object_or_404(Option, uuid=option_uuid)

        UserAnswer.objects.update_or_create(
            user_test=user_test,
            question=question,
            defaults={"selected_option": option}
        )

        return Response({"message": "Saqlandi"})

class FinishTestView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, user_test_id):
        user_test = UserTest.objects.get(id=user_test_id, user=request.user)

        if user_test.finished_at:
            return Response({"message": "Allaqachon tugatilgan"})

        user_test.finish()

        return Response({
            "message": "Test yakunlandi. Natija test tugagach hisoblanadi."
        })
    

class ResultListView(generics.ListAPIView):
    serializer_class = ResultSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Result.objects.filter(
            user_test__user=self.request.user
        ).order_by('-created_at')
    
class CalculateResultView(APIView):
    permission_classes = [IsAuthenticated]  # xohlasangiz IsAdminUser qiling

    def post(self, request, test_id):
        test = Test.objects.get(id=test_id)

        result = calculate_rasch_results(test)

        return Response({"message": result})
from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.tests.models import Test, UserTest, UserAnswer, Result
from django.db.models import Count, Q

class Command(BaseCommand):
    help = "Rasch model orqali natijalarni hisoblash"

    def handle(self, *args, **kwargs):
        self.stdout.write("🔥 Rasch calculation started...")

        tests = Test.objects.all()

        for test in tests:
            if test.is_available_now():
                continue  # hali tugamagan testni skip qilamiz

            user_tests = UserTest.objects.filter(test=test)

            if not user_tests.exists():
                continue

            questions = test.questions.all()
            total_users = user_tests.count()

            # 🔥 savol difficulty hisoblash
            difficulty = {}

            for q in questions:
                correct_count = UserAnswer.objects.filter(
                    question=q,
                    selected_option__is_true=True,
                    user_test__in=user_tests
                ).count()

                if total_users == 0:
                    diff = 0
                else:
                    diff = 1 - (correct_count / total_users)

                difficulty[q.id] = diff

            # 🔥 user score hisoblash
            for ut in user_tests:
                answers = ut.answers.all()

                score = 0

                for ans in answers:
                    if ans.is_correct():
                        score += difficulty.get(ans.question.id, 0)

                Result.objects.update_or_create(
                    user_test=ut,
                    defaults={
                        "total_questions": questions.count(),
                        "correct_answers": answers.filter(
                            selected_option__is_true=True
                        ).count(),
                        "score": score * 100
                    }
                )

        self.stdout.write("✅ Rasch calculation finished!")
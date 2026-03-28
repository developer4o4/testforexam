import os
import django
import random

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.local")
django.setup()

from apps.tests.models import Science, Department, Question, Option, Test, TestConfig

def run():
    # 1. SCIENCE
    science, _ = Science.objects.get_or_create(title="Matematika")

    # 2. DEPARTMENT
    department, _ = Department.objects.get_or_create(
        science=science,
        title="Tenglamalar"
    )

    # 3. QUESTIONS + OPTIONS
    questions = []
    for i in range(20):
        q = Question.objects.create(
            department=department,
            text=f"{i+1} + {i+2} = ?"
        )

        correct = (i + 1) + (i + 2)

        options = [
            correct,
            correct + 1,
            correct - 1,
            correct + 2
        ]

        random.shuffle(options)

        for opt in options:
            Option.objects.create(
                question=q,
                text=str(opt),
                is_true=(opt == correct)
            )

        questions.append(q)

    # 4. TEST
    test = Test.objects.create(
        title="Demo Test",
        price=0
    )

    # 5. TEST CONFIG (random savollar biriktiradi)
    TestConfig.objects.create(
        test=test,
        science=science,
        department=department,
        question_count=10
    )

    print("✅ DATA SUCCESSFULLY CREATED")
    print(f"Test ID: {test.id}")

if __name__ == "__main__":
    run()
from django.db import models
from config.basemodel import BaseModel
from django.utils.text import slugify
from django.utils import timezone
from datetime import time

class Science(BaseModel):
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, blank=True)

    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)


class Department(BaseModel):
    science = models.ForeignKey(Science, on_delete=models.CASCADE, related_name='departments')
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, blank=True)

    def __str__(self):
        return f"{self.science.title} -> {self.title}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)


class Question(BaseModel):
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField(help_text="Text, LaTeX yoki Image URL bo'lishi mumkin")

    def __str__(self):
        return self.text[:50]

class Option(BaseModel):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='options')
    text = models.TextField()
    is_true = models.BooleanField(default=False)

    def __str__(self):
        return self.text[:30]


class Test(BaseModel):
    title = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    slug = models.SlugField(unique=True, blank=True)

    # ✅ default bilan
    start_time = models.DateTimeField(default=timezone.now)      # 00:00
    end_time = models.DateTimeField(default=timezone.now)      # 23:59
    duration = models.PositiveIntegerField(default=120)    # 2 soat
    results_calculated = models.BooleanField(default=False)
    questions = models.ManyToManyField(Question, related_name='tests', blank=True)

    def __str__(self):
        return self.title
    
    def is_available_now(self):
        now = timezone.now()
        start = self.start_time
        end = self.end_time
        
        if start and end:
            # ikkalasini ham UTC ga o'tkazib solishtir
            if timezone.is_naive(start):
                start = timezone.make_aware(start)
            if timezone.is_naive(end):
                end = timezone.make_aware(end)
            return start <= now <= end
        return True

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)
    
class TestConfig(models.Model):
    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='configs')
    science = models.ForeignKey(Science, on_delete=models.CASCADE)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    question_count = models.PositiveIntegerField()

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        selected_questions = Question.objects.filter(
            department=self.department
        ).order_by('?')[:self.question_count]
        
        self.test.questions.add(*selected_questions)


from django.conf import settings
from datetime import timedelta
class UserTest(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    test = models.ForeignKey(Test, on_delete=models.CASCADE)
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    # Meta olib tashlandi

    def finish(self):
        if not self.finished_at:
            self.finished_at = timezone.now()
            self.save()

    def is_time_over(self):
        end_time = self.started_at + timedelta(minutes=self.test.duration)
        return timezone.now() >= end_time

    def remaining_time(self):
        end_time = self.started_at + timedelta(minutes=self.test.duration)
        return max((end_time - timezone.now()).total_seconds(), 0)
class UserAnswer(models.Model):
    user_test = models.ForeignKey(UserTest, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_option = models.ForeignKey(Option, on_delete=models.CASCADE)

    def is_correct(self):
        return self.selected_option.is_true

class Result(models.Model):
    user_test = models.OneToOneField(UserTest, on_delete=models.CASCADE, related_name='result')

    total_questions = models.IntegerField()
    correct_answers = models.IntegerField()
    score = models.FloatField()

    created_at = models.DateTimeField(auto_now_add=True)
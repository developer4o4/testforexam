from django.db import models
from config.basemodel import BaseModel
from django.utils.text import slugify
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
    
    questions = models.ManyToManyField(Question, related_name='tests', blank=True)

    def __str__(self):
        return self.title
    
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
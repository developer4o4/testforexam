from django.contrib import admin
from .models import (
    Science, Department, Question, Option,
    Test, TestConfig, UserTest, UserAnswer, Result
)

# 🔹 Inline Option (Question ichida ko‘rsatish uchun)
class OptionInline(admin.TabularInline):
    model = Option
    extra = 2


# 🔹 Question Admin
@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'department', 'short_text')
    list_filter = ('department',)
    search_fields = ('text',)
    inlines = [OptionInline]

    def short_text(self, obj):
        return obj.text[:50]


# 🔹 Science
@admin.register(Science)
class ScienceAdmin(admin.ModelAdmin):
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ('title',)


# 🔹 Department
@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'science')
    list_filter = ('science',)
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ('title',)


# 🔹 Option
@admin.register(Option)
class OptionAdmin(admin.ModelAdmin):
    list_display = ('id', 'question', 'is_true')
    list_filter = ('is_true',)
    search_fields = ('text',)


# 🔹 TestConfig
@admin.register(TestConfig)
class TestConfigAdmin(admin.ModelAdmin):
    list_display = ('test', 'science', 'department', 'question_count')
    list_filter = ('science', 'department')


# 🔹 Test
@admin.register(Test)
class TestAdmin(admin.ModelAdmin):
    list_display = ('title', 'price', 'start_time', 'end_time', 'duration', 'results_calculated')
    list_filter = ('results_calculated',)
    search_fields = ('title',)
    filter_horizontal = ('questions',)
    prepopulated_fields = {'slug': ('title',)}


# 🔹 UserTest
@admin.register(UserTest)
class UserTestAdmin(admin.ModelAdmin):
    list_display = ('user', 'test', 'started_at', 'finished_at')
    list_filter = ('test', 'started_at')
    search_fields = ('user__username',)


# 🔹 UserAnswer
@admin.register(UserAnswer)
class UserAnswerAdmin(admin.ModelAdmin):
    list_display = ('user_test', 'question', 'selected_option', 'is_correct_display')
    list_filter = ('selected_option',)

    def is_correct_display(self, obj):
        return obj.is_correct()
    is_correct_display.boolean = True


# 🔹 Result
@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = ('user_test', 'total_questions', 'correct_answers', 'score', 'created_at')
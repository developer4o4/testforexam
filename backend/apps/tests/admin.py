from django.contrib import admin
from django.utils.html import format_html
from .models import Science, Department, Question, Option, Test, TestConfig

# --- Inlines ---

class OptionInline(admin.TabularInline):
    model = Option
    extra = 4  # Standart 4 ta variant chiqaradi
    max_num = 6
    min_num = 2

class DepartmentInline(admin.TabularInline):
    model = Department
    extra = 1
    prepopulated_fields = {"slug": ("title",)}

class TestConfigInline(admin.TabularInline):
    model = TestConfig
    extra = 1
    # Science tanlanganda faqat unga tegishli departmentlar chiqishi uchun 
    # odatda autocomplete yoki uchinchi tomon kutubxonalari kerak, 
    # lekin standartda ham buni saqlaymiz.
    autocomplete_fields = ['science', 'department']

# --- ModelAdmin Classes ---

@admin.register(Science)
class ScienceAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'department_count', 'created_at')
    search_fields = ('title',)
    prepopulated_fields = {"slug": ("title",)}
    inlines = [DepartmentInline]

    def department_count(self, obj):
        return obj.departments.count()
    department_count.short_description = "Bo'limlar soni"


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'science', 'question_count', 'slug')
    list_filter = ('science',)
    search_fields = ('title', 'science__title')
    prepopulated_fields = {"slug": ("title",)}
    autocomplete_fields = ['science']

    def question_count(self, obj):
        return obj.questions.count()
    question_count.short_description = "Savollar soni"


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('short_text', 'department', 'option_count')
    list_filter = ('department__science', 'department')
    search_fields = ('text',)
    inlines = [OptionInline]
    autocomplete_fields = ['department']

    def short_text(self, obj):
        return format_html(f'<span title="{obj.text}">{obj.text[:70]}...</span>')
    short_text.short_description = "Savol matni"

    def option_count(self, obj):
        return obj.options.count()
    option_count.short_description = "Variantlar"


@admin.register(Test)
class TestAdmin(admin.ModelAdmin):
    list_display = ('title', 'price', 'config_summary', 'total_questions', 'created_at')
    search_fields = ('title',)
    prepopulated_fields = {"slug": ("title",)}
    inlines = [TestConfigInline]
    # filter_horizontal savollarni many-to-many tanlashni osonlashtiradi
    filter_horizontal = ('questions',) 

    def total_questions(self, obj):
        return obj.questions.count()
    total_questions.short_description = "Jami savollar"

    def config_summary(self, obj):
        configs = obj.configs.all()
        return ", ".join([f"{c.department.title} ({c.question_count}ta)" for c in configs])
    config_summary.short_description = "Tuzilishi"


@admin.register(TestConfig)
class TestConfigAdmin(admin.ModelAdmin):
    list_display = ('test', 'science', 'department', 'question_count')
    autocomplete_fields = ['test', 'science', 'department']
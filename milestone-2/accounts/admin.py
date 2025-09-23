from django.contrib import admin
<<<<<<< HEAD
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Category, SubCategory, Quiz, Question, QuizHistory, UserAnswer


class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ("email", "first_name", "last_name", "is_staff", "is_active")
    list_filter = ("is_staff", "is_active", "is_superuser")
    search_fields = ("email", "first_name", "last_name")
    ordering = ("email",)

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal info", {"fields": ("first_name", "last_name", "avatar", "preferences")}),
        ("Permissions", {
            "fields": (
                "is_active", "is_staff", "is_superuser", "groups", "user_permissions"
            )
        }),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": (
                "email", "password1", "password2", 
                "first_name", "last_name", "avatar", "preferences",
                "is_active", "is_staff", "is_superuser"
            ),
        }),
    )




@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "description", "created_at", "updated_at")
    search_fields = ("name",)


@admin.register(SubCategory)
class SubCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "created_at", "updated_at")
    search_fields = ("name",)
    list_filter = ("category",)


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "subcategory", "created_at", "updated_at")
    search_fields = ("title",)
    list_filter = ("category", "subcategory")


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("text", "quiz", "correct_answer")
    search_fields = ("text",)
    list_filter = ("quiz",)


@admin.register(QuizHistory)
class QuizHistoryAdmin(admin.ModelAdmin):
    list_display = ("user", "quiz", "score", "total_questions", "correct_answers", "started_at", "completed_at")
    list_filter = ("quiz", "user")


@admin.register(UserAnswer)
class UserAnswerAdmin(admin.ModelAdmin):
    list_display = ("history", "question", "selected_option", "is_correct")
    list_filter = ("is_correct", "selected_option")


# Register Custom User
admin.site.register(CustomUser, CustomUserAdmin)
=======

# Register your models here.
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'first_name', 'last_name', 'is_staff')
    ordering = ('email',)

# quiz/admin.py
from django.contrib import admin
from .models import Category, Subcategory, Quiz, Question, Option, Result, UserAnswer

# Inline models for better editing experience
class OptionInline(admin.TabularInline):
    model = Option
    extra = 4  # Show 4 empty option fields by default
    min_num = 2  # Minimum 2 options required

class QuestionInline(admin.TabularInline):
    model = Question
    extra = 1  # Show 1 empty question field by default
    show_change_link = True

class SubcategoryInline(admin.TabularInline):
    model = Subcategory
    extra = 1
    show_change_link = True

# Admin classes
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'created_at']
    search_fields = ['name']
    list_filter = ['created_at']
    inlines = [SubcategoryInline]  # Add subcategories directly from category

@admin.register(Subcategory)
class SubcategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'created_at']
    search_fields = ['name', 'category__name']
    list_filter = ['category', 'created_at']
    autocomplete_fields = ['category']  # Searchable dropdown for category

@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'subcategory', 'created_by', 'difficulty', 'time_limit', 'is_active']
    list_filter = ['category', 'difficulty', 'is_active', 'created_at']
    search_fields = ['title', 'description']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [QuestionInline]  # Add questions directly from quiz
    autocomplete_fields = ['category', 'subcategory', 'created_by']
    
    # Prepopulate fields based on selected category
    def get_changeform_initial_data(self, request):
        return {'created_by': request.user}

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['quiz', 'question_text_truncated', 'question_type', 'difficulty', 'marks', 'order']
    list_filter = ['question_type', 'difficulty', 'created_at']
    search_fields = ['question_text', 'quiz__title']
    ordering = ['quiz', 'order']
    inlines = [OptionInline]  # Add options directly from question
    autocomplete_fields = ['quiz']
    
    def question_text_truncated(self, obj):
        return obj.question_text[:50] + '...' if len(obj.question_text) > 50 else obj.question_text
    question_text_truncated.short_description = 'Question Text'

@admin.register(Option)
class OptionAdmin(admin.ModelAdmin):
    list_display = ['question', 'option_text_truncated', 'is_correct', 'order']
    list_filter = ['is_correct']
    search_fields = ['option_text', 'question__question_text']
    autocomplete_fields = ['question']
    
    def option_text_truncated(self, obj):
        return obj.option_text[:30] + '...' if len(obj.option_text) > 30 else obj.option_text
    option_text_truncated.short_description = 'Option Text'

@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = ['user', 'quiz', 'score', 'total_questions', 'time_taken_minutes', 'passed', 'completed_at']
    list_filter = ['passed', 'completed_at', 'quiz__category']
    search_fields = ['user__username', 'quiz__title']
    readonly_fields = ['completed_at']
    autocomplete_fields = ['user', 'quiz']
    
    def time_taken_minutes(self, obj):
        return f"{obj.time_taken.total_seconds() // 60} min"
    time_taken_minutes.short_description = 'Time Taken'

@admin.register(UserAnswer)
class UserAnswerAdmin(admin.ModelAdmin):
    list_display = ['result_user', 'quiz_title', 'question_truncated', 'is_correct']
    list_filter = ['is_correct', 'result__quiz__category']
    search_fields = ['result__user__username', 'question__question_text']
    readonly_fields = ['result', 'question', 'option_chosen', 'answer_text', 'is_correct']
    autocomplete_fields = ['result', 'question', 'option_chosen']
    
    def result_user(self, obj):
        return obj.result.user.username
    result_user.short_description = 'User'
    
    def quiz_title(self, obj):
        return obj.result.quiz.title
    quiz_title.short_description = 'Quiz'
    
    def question_truncated(self, obj):
        return obj.question.question_text[:30] + '...' if len(obj.question.question_text) > 30 else obj.question.question_text
    question_truncated.short_description = 'Question'
>>>>>>> e517095f9806275ffa5014f1ed63846dfa76cfee

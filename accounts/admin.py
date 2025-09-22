from django.contrib import admin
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

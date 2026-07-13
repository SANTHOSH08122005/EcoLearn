from django.db import models

# Create your models here.
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone

class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email required')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save()
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)

class CustomUser(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=30, blank=True)
    last_name = models.CharField(max_length=30, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    preferences = models.TextField(null=True, blank=True)


    objects = CustomUserManager()
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.email

from django.db import models

class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)  # only auto_now_add
    updated_at = models.DateTimeField(auto_now=True)      # only auto_now

    class Meta:
        abstract = True


class Category(BaseModel):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class SubCategory(BaseModel):
    name = models.CharField(max_length=100)
    category = models.ForeignKey(Category, related_name='subcategories', on_delete=models.CASCADE)

    def __str__(self):
        return self.name


class Quiz(BaseModel):
    DIFFICULTY_CHOICES = [
        ("easy", "Easy"),
        ("medium", "Medium"),
        ("hard", "Hard"),
    ]

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    category = models.ForeignKey(Category, related_name='quizzes', on_delete=models.CASCADE)
    subcategory = models.ForeignKey(SubCategory, related_name='quizzes', on_delete=models.CASCADE, null=True, blank=True)

    # NEW: difficulty for the quiz (default medium so migrations are smooth)
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default="medium")

    def __str__(self):
        return self.title



class Question(BaseModel):
    ANSWER_CHOICES = [
        ("A", "Option A"),
        ("B", "Option B"),
        ("C", "Option C"),
        ("D", "Option D"),
    ]

    quiz = models.ForeignKey(Quiz, related_name='questions', on_delete=models.CASCADE)
    text = models.TextField()

    option1 = models.CharField(max_length=255, default="Option 1")
    option2 = models.CharField(max_length=255, default="Option 2")
    option3 = models.CharField(max_length=255, default="Option 3")
    option4 = models.CharField(max_length=255, default="Option 4")

    correct_answer = models.CharField(
        choices=ANSWER_CHOICES,
        max_length=1,
        default="A"
    )

    
    explanation = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.text

    
    def get_option_text(self, key):
        mapping = {
            "A": self.option1,
            "B": self.option2,
            "C": self.option3,
            "D": self.option4,
        }
        return mapping.get(key, "")


class QuizHistory(BaseModel):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='quiz_histories')
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='quiz_histories')
    score = models.FloatField(default=0)
    total_questions = models.PositiveIntegerField(default=0)
    correct_answers = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    
    time_limit_seconds = models.PositiveIntegerField(default=0)

class UserAnswer(BaseModel):
    ANSWER_CHOICES = [
        ("A", "Option A"),
        ("B", "Option B"),
        ("C", "Option C"),
        ("D", "Option D"),
    ]

    history = models.ForeignKey(
        QuizHistory,
        related_name='user_answers',
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    question = models.ForeignKey(Question, on_delete=models.CASCADE)

    # allow NULL for migration, later enforce required
    selected_option = models.CharField(
        choices=ANSWER_CHOICES,
        max_length=1,
        null=True,
        blank=True
    )

    is_correct = models.BooleanField(default=False)



from django.contrib.auth.models import User
from django.db import models

from django.conf import settings
from django.db import models

from django.conf import settings
from django.db import models
from datetime import date

from django.db import models
from django.conf import settings
from datetime import date

class UserProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile"
    )
    xp = models.PositiveIntegerField(default=0)
    level = models.PositiveIntegerField(default=1)
    streak_count = models.PositiveIntegerField(default=0)
    eco_points = models.PositiveIntegerField(default=0)
    last_quiz_date = models.DateField(null=True, blank=True)
    badges = models.ManyToManyField("Badge", blank=True)

    
    profile_pic = models.ImageField(upload_to="profiles/", blank=True, null=True)
    bio = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"

    
    def add_xp(self, points):
        self.xp += points
        self.level = 1 + (self.xp // 100)  
        self.save()

    def add_eco_points(self, points):
        self.eco_points += points
        self.save()

    
    def update_streak(self, today=None):
        if today is None:
            today = date.today()
        if self.last_quiz_date:
            diff = (today - self.last_quiz_date).days
            if diff == 1:  
                self.streak_count += 1
            elif diff > 1:  
                self.streak_count = 1
        else:
            self.streak_count = 1

        self.last_quiz_date = today
        self.save()

    
    def get_level(self):
        return 1 + (self.xp // 100)

    def get_xp_for_next_level(self):
        return 100 - (self.xp % 100)



class Badge(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    icon = models.CharField(max_length=200, blank=True, null=True)  # could be a path or emoji

    def __str__(self):
        return self.name
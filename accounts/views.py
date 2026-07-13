from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .forms import CustomUserCreationForm  # ← MUST be CustomUserCreationForm
from .forms import ProfileUpdateForm
from .forms import QuizStartForm
from django.http import JsonResponse


def register(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, "accounts/register.html", {"form": form})


def user_login(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, "accounts/login.html", {"form": form})


from django.db.models import F

from django.db.models import Avg
from django.contrib.auth.decorators import login_required

@login_required
def dashboard(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    
    histories = QuizHistory.objects.filter(user=request.user).select_related("quiz")
    total_score = sum(h.score for h in histories)
    avg_score = total_score / histories.count() if histories else 0

    
    leaderboard = UserProfile.objects.select_related("user").order_by("-xp")[:10]

    
    incomplete_quizzes = QuizHistory.objects.filter(
        user=request.user, completed_at__isnull=True
    )

    
    current_level = profile.get_level()
    xp_for_current = (current_level - 1) * 100
    xp_for_next = current_level * 100
    xp_progress = ((profile.xp - xp_for_current) / (xp_for_next - xp_for_current)) * 100
    trees_saved = profile.xp // 50
    co2_saved = round(profile.xp * 0.2, 1)
    if profile.xp >= 1000:
        eco_rank = "👑 Sustainability Master"
    elif profile.xp >= 600:
        eco_rank = "🏆 Earth Guardian"
    elif profile.xp >= 300:
        eco_rank = "🌳 Eco Warrior"
    elif profile.xp >= 100:
        eco_rank = "🌿 Green Explorer"
    else:
        eco_rank = "🌱 Eco Rookie"

    
    scores_over_time = histories.order_by("started_at").values("started_at", "score")

    
    category_scores = (
        histories.values("quiz__category")
        .annotate(avg_score=Avg("score"))
        .order_by("quiz__category")
    )

    context = {
        "profile": profile,
        "level": current_level,
        "xp_for_next_level": xp_for_next - profile.xp,
        "xp_progress": xp_progress,
        "streak": profile.streak_count,
        "avg_score": avg_score,
        "total_quizzes": histories.count(),
        "leaderboard": leaderboard,
        "incomplete_quizzes": incomplete_quizzes,
        "histories": histories, 
        "trees_saved": trees_saved,
        "co2_saved": co2_saved,
        "eco_rank": eco_rank,
        "scores_over_time": list(scores_over_time),
        "category_scores": list(category_scores),
    }
    return render(request, "accounts/dashboard.html", context)








from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import ProfileUpdateForm

@login_required
def profile_view(request):
    """Display user profile details"""
    profile = request.user.profile
    return render(request, "accounts/profile.html", {"profile": profile})




@login_required
def profile_update(request):
    """Update user profile"""
    profile = request.user.profile
    if request.method == "POST":
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect("profile")
    else:
        form = ProfileUpdateForm(instance=profile)
    return render(request, "accounts/profile_update.html", {"form": form})



import json, re
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib import messages

from .forms import QuizStartForm
from .models import Category, SubCategory, Quiz, Question, QuizHistory, UserAnswer , Badge

from quizapp.helpers.gemini_generator import generate_with_gemini



from datetime import timedelta
from django.utils import timezone

@login_required
def start_quiz(request):
    
    if request.method == "POST":
        form = QuizStartForm(request.POST)
        form.fields['category'].queryset = Category.objects.all()
        form.fields['subcategory'].queryset = SubCategory.objects.all()

        if form.is_valid():
            category = form.cleaned_data['category']
            subcategory = form.cleaned_data['subcategory']
            num_questions = form.cleaned_data['num_questions']
            difficulty = form.cleaned_data['difficulty']

            
            time_per_question = {
                "easy": 60,    
                "medium": 90,  
                "hard": 120     
            }
            t_per_q = time_per_question.get(difficulty, 45)
            total_seconds = num_questions * t_per_q

            
            title = f"AI Quiz - {category.name}" + (f" / {subcategory.name}" if subcategory else "")
            quiz = Quiz.objects.create(
                title=title,
                description="Generated by AI",
                category=category,
                subcategory=subcategory,
                difficulty=difficulty
            )

            
            try:
                
                questions = generate_with_gemini(category.name, subcategory.name if subcategory else "", num_questions)
            except Exception as e:
                messages.error(request, f"Failed to generate questions: {e}")
                quiz.delete()
                return render(request, "accounts/start_quiz.html", {"form": form})

            created = 0
            for item in questions:
                opts = item.get("options") or []
                if isinstance(opts, dict):
                    
                    opts = [opts.get("A"), opts.get("B"), opts.get("C"), opts.get("D")]
                if not isinstance(opts, list) or len(opts) < 4:
                    continue
                correct = (item.get("correct_answer") or item.get("answer") or "A").strip().upper()[:1]
                if correct not in ("A","B","C","D"):
                    correct = "A"

                Question.objects.create(
                    quiz=quiz,
                    text=item.get("question","")[:2000],
                    option1=opts[0],
                    option2=opts[1],
                    option3=opts[2],
                    option4=opts[3],
                    correct_answer=correct,
                    explanation=item.get("explanation", "")   
                )
                created += 1

            if created == 0:
                quiz.delete()
                messages.error(request, "AI returned no valid questions. Try again.")
                return render(request, "accounts/start_quiz.html", {"form": form})

            
            history = QuizHistory.objects.create(
                user=request.user,
                quiz=quiz,
                total_questions=created,
                time_limit_seconds=total_seconds,
                started_at=timezone.now()
            )

            
            return redirect("take_quiz", history_id=history.id, index=1)
    else:
        form = QuizStartForm()
        form.fields['category'].queryset = Category.objects.all()
        form.fields['subcategory'].queryset = SubCategory.objects.all()

    return render(request, "accounts/start_quiz.html", {"form": form})





from datetime import timedelta

@login_required
def take_quiz(request, history_id, index: int):
    history = get_object_or_404(QuizHistory, id=history_id, user=request.user)

    
    if history.time_limit_seconds and history.started_at:
        allowed_end = history.started_at + timedelta(seconds=history.time_limit_seconds)
        if timezone.now() > allowed_end:
            
            answers = history.user_answers.all()
            correct_count = answers.filter(is_correct=True).count()
            history.correct_answers = correct_count
            history.total_questions = history.total_questions or history.quiz.questions.count()
            history.score = (correct_count / history.total_questions) * 100.0 if history.total_questions else 0
            history.completed_at = history.completed_at or timezone.now()
            history.save()
            return redirect("quiz_result", history_id=history.id)
    else:
        allowed_end = None

    questions = list(history.quiz.questions.order_by("id"))
    total = len(questions)
    index = int(index)

    if total == 0:
        messages.error(request, "This quiz has no questions.")
        return redirect("dashboard")

    if index < 1 or index > total:
        return redirect("take_quiz", history_id=history.id, index=1)

    q = questions[index - 1]
    ua = UserAnswer.objects.filter(history=history, question=q).first()
    selected = ua.selected_option if ua else None

    if request.method == "POST":
        choice = request.POST.get("selected_option")
        if choice in ("A","B","C","D"):
            is_correct = (choice == q.correct_answer)
            if ua:
                ua.selected_option = choice
                ua.is_correct = is_correct
                ua.save()
            else:
                UserAnswer.objects.create(history=history, question=q, selected_option=choice, is_correct=is_correct)

        
        if "prev" in request.POST:
            return redirect("take_quiz", history_id=history.id, index=max(1, index-1))
        if "next" in request.POST:
            return redirect("take_quiz", history_id=history.id, index=min(total, index+1))
        if "finish" in request.POST:
            answers = history.user_answers.all()
            correct_count = answers.filter(is_correct=True).count()
            history.correct_answers = correct_count
            history.total_questions = total
            history.score = (correct_count / total) * 100.0 if total else 0
            history.completed_at = timezone.now()
            history.save()
            return redirect("quiz_result", history_id=history.id)

    
    options = [
        {"key": "A", "text": q.option1},
        {"key": "B", "text": q.option2},
        {"key": "C", "text": q.option3},
        {"key": "D", "text": q.option4},
    ]

    
    end_timestamp = int((history.started_at + timedelta(seconds=history.time_limit_seconds)).timestamp()) if history.time_limit_seconds else None

    context = {
        "history": history,
        "question": q,
        "index": index,
        "total": total,
        "selected": selected,
        "is_first": index == 1,
        "is_last": index == total,
        "options": options,                
        "end_timestamp": end_timestamp,    
    }
    return render(request, "accounts/take_quiz.html", context)




from django.utils import timezone
from datetime import timedelta
from .models import UserProfile


from datetime import timedelta
from django.utils import timezone
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required

@login_required
def quiz_result(request, history_id):
    history = get_object_or_404(QuizHistory, id=history_id, user=request.user)

    
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    
    xp_gained = history.correct_answers * 10
    eco_points_gained = history.correct_answers * 5

    profile.add_xp(xp_gained)
    profile.add_eco_points(eco_points_gained)

    
    today = timezone.now().date()
    profile.update_streak(today)  

    if profile.eco_points >= 50:
        badge, _ = Badge.objects.get_or_create(
            name="🌱 Green Learner",
            description="Earned 50 Eco Points"
        )
        profile.badges.add(badge)

    if profile.eco_points >= 100:
        badge, _ = Badge.objects.get_or_create(
            name="🌿 Eco Explorer",
            description="Earned 100 Eco Points"
        )
        profile.badges.add(badge)

    if profile.eco_points >= 200:
        badge, _ = Badge.objects.get_or_create(
            name="🌳 Tree Saver",
            description="Earned 200 Eco Points"
        )
        profile.badges.add(badge)

    if profile.eco_points >= 500:
        badge, _ = Badge.objects.get_or_create(
            name="🏆 Eco Champion",
            description="Earned 500 Eco Points"
        )
        profile.badges.add(badge)
        profile.save()

    
    answers = []
    for ua in history.user_answers.select_related("question"):
        q = ua.question
        mapping = {
            "A": q.option1,
            "B": q.option2,
            "C": q.option3,
            "D": q.option4,
        }
        answers.append({
            "question": q.text,
            "your_answer": mapping.get(ua.selected_option, "Not answered"),
            "is_correct": ua.is_correct,
            "correct_answer": mapping.get(q.correct_answer, ""),
            "explanation": q.explanation,
        })

    context = {
        "history": history,
        "answers": answers,
        "xp_gained": xp_gained,
        "eco_points_gained": eco_points_gained,
        "profile": profile,
        "level": profile.get_level(),                 
        "xp_for_next_level": profile.get_xp_for_next_level(),  
        "streak": profile.streak_count,
        "badges": profile.badges.all(),
    }
    return render(request, "accounts/quiz_result.html", context)




@login_required
def quiz_history(request):
    histories = QuizHistory.objects.filter(user=request.user).order_by("-started_at")
    return render(request, "accounts/quiz_history.html", {"histories": histories})


from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import User
from rapidfuzz import fuzz, process
import json
from accounts.models import QuizHistory  


INTENTS = {
    "start_quiz": ["start quiz", "how to start", "begin quiz", "quiz start"],
    "profile": ["profile", "my profile", "update profile", "account info"],
    "performance": ["performance", "score", "results", "my score", "my performance"],
    "leaderboard": ["leaderboard", "rank", "top users", "ranking"],
    "quiz_count": ["how many quizzes", "quiz count", "number of quizzes"],
    "xp_level": ["xp", "level", "experience points", "my level"]
}

@csrf_exempt
def chatbot_response(request):
    if request.method == "POST":
        data = json.loads(request.body)
        message = data.get("message", "").lower()
        user = request.user

        reply = "I'm here to help with Quiz App related questions!"

        
        matched_intent = None
        for intent, keywords in INTENTS.items():
            for kw in keywords:
                if fuzz.partial_ratio(kw, message) > 70:  
                    matched_intent = intent
                    break
            if matched_intent:
                break

        
        if matched_intent == "start_quiz":
            reply = "You can start a quiz from the 'Start Quiz' tab!"
        elif matched_intent == "profile":
            reply = "Go to 'My Profile' to update your information."
        elif matched_intent == "leaderboard":
            reply = "You can see the leaderboard under the 'Leaderboard' tab."
        elif matched_intent == "performance":
            if user.is_authenticated:
                results = QuizHistory.objects.filter(user=user).order_by('-date_taken')
                if results.exists():
                    last_result = results.first()
                    reply = f"Your last quiz score was {last_result.score}/{last_result.total}."
                else:
                    reply = "You haven't taken any quizzes yet."
            else:
                reply = "Please log in to see your performance."
        elif matched_intent == "quiz_count":
            if user.is_authenticated:
                count = QuizHistory.objects.filter(user=user).count()
                reply = f"You have attempted {count} quizzes so far."
            else:
                reply = "Please log in to check your quiz history."
        elif matched_intent == "xp_level":
            if user.is_authenticated:
                profile = getattr(user, 'profile', None)
                if profile:
                    reply = f"Your current XP is {profile.xp} and your level is {profile.level}."
                else:
                    reply = "XP and level information not found for your account."
            else:
                reply = "Please log in to see your XP and level."
        else:
            
            reply = (
                "I can help you with Quiz App questions like:\n"
                "- How to start a quiz\n"
                "- Checking your profile\n"
                "- Seeing your performance and score\n"
                "- Viewing the leaderboard\n"
                "- How many quizzes you have taken\n"
                "- Your XP and level\n"
                "Try asking any of these!"
            )

        return JsonResponse({"reply": reply})

    return JsonResponse({"reply": "Invalid request method."})

def get_subcategories(request, category_id):

    subcategories = SubCategory.objects.filter(
        category_id=category_id
    )

    data = []

    for sub in subcategories:
        data.append({
            "id": sub.id,
            "name": sub.name
        })

    return JsonResponse(data, safe=False)

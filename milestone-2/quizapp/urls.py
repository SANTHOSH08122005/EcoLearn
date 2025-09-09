from django.urls import path
from django.contrib import admin
from django.contrib.auth.views import LogoutView
from accounts import views

<<<<<<< HEAD

=======
>>>>>>> e517095f9806275ffa5014f1ed63846dfa76cfee
urlpatterns = [
    path('admin/', admin.site.urls),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('logout/', LogoutView.as_view(next_page='login'), name='logout'),
<<<<<<< HEAD
    path('profile/update/', views.profile_update, name='profile_update'),

    # quiz flows
    path('start-quiz/', views.start_quiz, name='start_quiz'),
    path('quiz/<int:history_id>/<int:index>/', views.take_quiz, name='take_quiz'),
    path('quiz/<int:history_id>/result/', views.quiz_result, name='quiz_result'),
    path("quiz-history/", views.quiz_history, name="quiz_history"),
]
=======
]
>>>>>>> e517095f9806275ffa5014f1ed63846dfa76cfee

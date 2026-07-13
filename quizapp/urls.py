from django.urls import path
from django.contrib import admin
from django.contrib.auth.views import LogoutView
from accounts import views
from django.conf.urls.static import static
from django.conf import settings



urlpatterns = [
    path('admin/', admin.site.urls),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', LogoutView.as_view(next_page='login'), name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/update/', views.profile_update, name='profile_update'),
    path('start-quiz/', views.start_quiz, name='start_quiz'),
    path("get-subcategories/<int:category_id>/", views.get_subcategories, name="get_subcategories"),
    path('quiz/<int:history_id>/<int:index>/', views.take_quiz, name='take_quiz'),
    path('quiz/<int:history_id>/result/', views.quiz_result, name='quiz_result'),
    path('quiz-history/', views.quiz_history, name='quiz_history'),
    path("chatbot-response/", views.chatbot_response, name="chatbot_response"), 
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

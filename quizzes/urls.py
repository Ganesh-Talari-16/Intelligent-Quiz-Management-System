from django.urls import path
from . import views

app_name = 'quizzes'
urlpatterns = [
    path('', views.quiz_list, name='list'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('take/<int:template_id>/', views.take_quiz, name='take'),
    path('submit/<uuid:attempt_id>/', views.submit_quiz, name='submit'),
    path('result/<uuid:attempt_id>/', views.result, name='result'),
]

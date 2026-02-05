from django.urls import path
from . import views

app_name = 'tasks'

urlpatterns = [
    path('videos/', views.video_tasks_view, name='videos'),
    path('videos/<int:video_id>/claim/', views.claim_video_reward, name='claim_video'),
    path('trivia/', views.trivia_lobby, name='trivia'),
    path('trivia/lobby/', views.trivia_lobby, name='trivia_lobby'),
    path('trivia/start/<int:booklet_id>/', views.start_booklet, name='start_booklet'),
    path('trivia/play/', views.trivia_view, name='trivia_view'),
    path('trivia/<int:question_id>/answer/', views.answer_trivia, name='answer_trivia'),
]

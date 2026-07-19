from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.student_dashboard, name='student_dashboard'),
    path('take-quiz/', views.take_quiz, name='take_quiz'), 
    
    # New paths for Weekly Tests
    path('weekly-tests/', views.weekly_test_hub, name='weekly_test_hub'),
    path('take-weekly-test/<int:test_id>/', views.take_weekly_test, name='take_weekly_test'),
    path('view-test-pdf/<int:test_id>/', views.view_test_pdf, name='view_test_pdf'),
    path('weekly-timetable/', views.weekly_timetable, name='weekly_timetable'),
    path('ask-ai/', views.ask_ai, name='ask_ai'),
    path('performance/', views.performance_dashboard, name='performance_dashboard'),
    path('test-archive/', views.student_test_archive, name='student_test_archive'),
    path('result/<int:attempt_id>/', views.test_result, name='test_result'),
]
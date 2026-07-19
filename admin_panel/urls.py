from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('manage-students/', views.manage_students, name='manage_students'),
    path('student-profile/<int:student_id>/', views.student_profile, name='student_profile'),
    path('prepare-test/', views.prepare_test, name='prepare_test'),
    path('ai-generate/', views.ai_generate_test, name='ai_generate_test'),
    path('test-archive/', views.admin_test_archive, name='admin_test_archive'),
]
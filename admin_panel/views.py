# admin_panel/views.py

# Add only the imports we need for Day 3
# from quiz.forms import QuestionForm # REMOVED
# from quiz.models import Question, QuizResult, WeeklyTestResult # REMOVED
from users.models import Profile, StudentGroup
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError

from django.db.models import Avg, Count

# These are the ONLY models/forms we need RIGHT NOW
from planner.models import Subject, ScheduledDay
from planner.forms import SubjectForm, ScheduledDayForm
from quiz.models import StudentTestAttempt

# This is the new, simple Admin Dashboard view for Day 3
@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        return redirect('student_dashboard')

    if 'schedule_submit' in request.POST:
        schedule_form = ScheduledDayForm(request.POST)
        if schedule_form.is_valid():
            try:
                schedule_form.save()
                messages.success(request, 'Day has been scheduled!')
            except IntegrityError:
                messages.error(request, 'This date is already scheduled. Find it below and update it.')
            return redirect('admin_dashboard')
        else:
            messages.error(request, 'Error in scheduling form.')
            
    if 'subject_submit' in request.POST:
        subject_form = SubjectForm(request.POST)
        if subject_form.is_valid():
            try:
                subject_form.save()
                messages.success(request, f"New subject '{subject_form.cleaned_data['name']}' added!")
            except IntegrityError:
                messages.error(request, 'A subject with this name already exists.')
            return redirect('admin_dashboard')

    # If it's a GET request (or form was invalid), set up the context
    schedule_form = ScheduledDayForm()
    subject_form = SubjectForm()
    
    # Get ONLY the current week's schedule
    from datetime import date, timedelta
    today = date.today()
    start_of_week = today - timedelta(days=today.weekday())
    end_of_week = start_of_week + timedelta(days=6)
    
    all_scheduled_days = ScheduledDay.objects.filter(
        date__range=[start_of_week, end_of_week]
    ).order_by('date')
    
    # Dynamic Leaderboard for Admin
    all_groups_leaderboard = StudentGroup.objects.annotate(
        avg_score=Avg('profiles__user__test_attempts__score')
    ).order_by('-avg_score')[:5]
    
    context = {
        'schedule_form': schedule_form,
        'subject_form': subject_form,
        'all_scheduled_days': all_scheduled_days,
        'all_groups_leaderboard': all_groups_leaderboard,
    }
    return render(request, 'admin_dashboard.html', context)

@login_required
def manage_students(request):
    if not request.user.is_staff:
        return redirect('student_dashboard')

    # Get all groups with their members and average scores
    groups = StudentGroup.objects.annotate(
        avg_score=Avg('profiles__user__test_attempts__score')
    ).prefetch_related('profiles__user').all()

    context = {
        'groups': groups
    }
    return render(request, 'manage-students.html', context)

@login_required
def student_profile(request, student_id):
    """
    Detailed student profile view for administrators.
    Calculates dynamic ranks and performance metrics.
    """
    if not request.user.is_staff:
        return redirect('student_dashboard')

    try:
        student = User.objects.get(id=student_id, is_staff=False)
        profile, _ = Profile.objects.get_or_create(user=student)
        quiz_results = StudentTestAttempt.objects.filter(student=student).order_by('-completed_at')
        
        # Dynamic Performance Metrics
        # 1. Total Tests Attempted
        total_tests = quiz_results.count()
        
        # 2. Average Score
        avg_score = quiz_results.aggregate(Avg('score'))['score__avg'] or 0
        
        # 3. Last Score
        last_attempt = quiz_results.first()
        last_score_str = f"{last_attempt.score}/{last_attempt.total_marks}" if last_attempt else "N/A"
        
        # 4. Group Ranking
        group_rank = "N/A"
        if profile.group:
            # Simple leaderboard logic for context
            leaderboard = StudentGroup.objects.annotate(
                avg_score=Avg('profiles__user__test_attempts__score')
            ).order_by('-avg_score')
            
            for i, group in enumerate(leaderboard, 1):
                if group.id == profile.group.id:
                    group_rank = i
                    break

    except User.DoesNotExist:
        messages.error(request, 'Student not found.')
        return redirect('manage_students')

    context = {
        'student': student,
        'profile': profile,
        'quiz_results': quiz_results,
        'total_tests': total_tests,
        'avg_score': round(float(avg_score), 1),
        'last_score_str': last_score_str,
        'group_rank': group_rank,
    }
    return render(request, 'student_profile.html', context)

@login_required
def prepare_test(request):
    if not request.user.is_staff:
        return redirect('student_dashboard')
    
    messages.info(request, "Manual question entry is disabled. Use AI Generation.")
    return redirect('admin_dashboard')

# --- We will add the other views below this line in the next steps ---
from core.utils.ai_helper import generate_quiz_questions
# from quiz.models import Question

@login_required
def ai_generate_test(request):
    if not request.user.is_staff:
        return redirect('student_dashboard')

    if request.method == 'POST':
        topic = request.POST.get('topic')
        test_date_str = request.POST.get('test_date')
        count = int(request.POST.get('count') or 10)
        time_limit = int(request.POST.get('time_limit') or 30)
        instructions = request.POST.get('instructions', '')
        
        # Difficulty distribution (optional)
        easy_count = int(request.POST.get('easy') or 0)
        medium_count = int(request.POST.get('medium') or 0)
        hard_count = int(request.POST.get('hard') or 0)
        
        if not topic or not test_date_str:
            messages.error(request, "Please enter both topic and test date.")
            return redirect('ai_generate_test')

        # Constraint: The SPECIFIC date must be marked as a 'Test Day'
        from datetime import datetime
        try:
            test_date = datetime.strptime(test_date_str, '%Y-%m-%d').date()
        except ValueError:
            messages.error(request, "Invalid date format.")
            return redirect('ai_generate_test')

        # Automatically Ensure the date is marked as a 'Test Day' in the Schedule
        scheduled_test, created = ScheduledDay.objects.get_or_create(date=test_date)
        if not scheduled_test.is_test:
            scheduled_test.is_test = True
            scheduled_test.save()
            
        # Admin is no longer blocked by manual scheduling
        
        # Build difficulty distribution
        difficulty_dist = {}
        if easy_count > 0:
            difficulty_dist['easy'] = easy_count
        if medium_count > 0:
            difficulty_dist['medium'] = medium_count
        if hard_count > 0:
            difficulty_dist['hard'] = hard_count
        
        # If no distribution specified, use count
        if not difficulty_dist:
            difficulty_dist = None
            total_questions = count
        else:
            total_questions = sum(difficulty_dist.values())
            
        generated_data = generate_quiz_questions(topic, total_questions, difficulty_dist)
        
        if not generated_data:
             messages.error(request, "AI failed to generate questions. Check API Key or try again.")
        else:
            from quiz.models import TestDocument
            from core.utils.pdf_generator import generate_test_pdf
            from django.core.files.base import ContentFile
            
            # Check if this was a smart fallback (mock data)
            is_fallback = False
            if generated_data and len(generated_data) > 0:
                # Check for a signature of the mock data (e.g. 'Conceptual Question about' in the first question)
                first_q = generated_data[0].get('question', '')
                if "Conceptual Question about" in first_q or "What is the output of 'print(type([]))'?" in first_q:
                    is_fallback = True

            # Create TestDocument
            test_doc = TestDocument.objects.create(
                topic=topic,
                test_date=test_date,
                created_by=request.user,
                quiz_data=generated_data,
                time_limit_minutes=time_limit,
                difficulty_distribution=difficulty_dist or {},
                total_questions=total_questions,
                admin_instructions=instructions
            )
            
            # Generate PDF
            try:
                pdf_buffer = generate_test_pdf(topic, generated_data, instructions)
                pdf_filename = f"test_{test_doc.id}_{topic.replace(' ', '_')}.pdf"
                test_doc.pdf_file.save(pdf_filename, ContentFile(pdf_buffer.getvalue()), save=True)
                
                if is_fallback:
                    messages.warning(request, f"AI Quota Reached: Test '{topic}' created using high-quality fallback questions. Real AI will resume once your quota resets.")
                else:
                    messages.success(request, f"Test '{topic}' generated successfully by AI with {total_questions} questions!")
            except Exception as e:
                messages.warning(request, f"Test created but PDF generation failed: {e}")
            
            return redirect('admin_test_archive')
    
    return render(request, 'admin_panel/ai_generate_quiz.html')

@login_required
def admin_test_archive(request):
    if not request.user.is_staff:
        return redirect('student_dashboard')
        
    # Get all tests, newest first
    from quiz.models import TestDocument
    all_tests = TestDocument.objects.all().order_by('-created_at')
    
    context = {
        'all_tests': all_tests
    }
    return render(request, 'admin_panel/test_archive.html', context)
